# Rogersville: After the Quiet — survival design

Status: **planning only.** This document changes no game code. It records the
plan to turn the existing skate game into a post-apocalyptic survival and
base-building game, in the spirit of Fallout, but with its own lore and names.

Written 2026-12-14. The shipped game is still the 2:00 skate run in
`index.html` + `web/game.js`.

## Open decisions (decide first)

| # | Decision | Options | Recommendation |
|---|---|---|---|
| 1 | **Base site** | US-72 strip (tyre shop / fuel back lot), Turner Lindsey farm field, Town Hall yard | US-72 strip: near the spawn, near early loot, room for vehicles |
| 2 | **Day length** | One 2:00 run per day, or two runs per day | One 2:00 run. Day 1 is a 4:00 one-way ride from the entrance; later days return to 2:00. Test two runs later |
| 3 | **Combat scope** | Evade and shove only, or add a simple melee weapon | Evade, shove, traps. No guns and no weapon tree in the first cut |
| 4 | **Story weight** | Light quests and factions, or a full 10-day campaign | Light. One main goal (the Beacon), four factions, eight side quests |
| 5 | **Mode split** | Replace the skate run, or add survival as a second mode | Add survival as a second mode. Keep the 2:00 run and Free Skate as they are |
| 6 | **Save storage** | `localStorage` first, or IndexedDB from day one | `localStorage` with a versioned key. Move to IndexedDB only if the save grows past the quota |

## Current build — Day 1 entrance slice (2026-12-14)

The first playable survival slice is in the game. It is a vertical slice, not the
full loop.

- **Start:** the title button **Begin · Day 1** starts at the west Rogersville
town limit on US-72, at the town sign by the First Creek bridge.
- **Spawn:** scene metres (1500, -2405), facing east. The sign is at
(1536, -2430), a quarantine barricade with a skate-width gap at x = 1540, and a
BRIDGE OUT board at the crossing.
- **Clock:** 4:00 game-time day, dawn to night. The clock uses the same
  simulation time as movement, so a slow phone gets the same 4 minutes of
  movement; the day takes longer in real time.
- **HUD:** day, clock, phase, four needs, haul, objective, prompt and intro card.
- **Loot:** 10 searchable nodes on the ride in. Hold E or the Use button for
1.2 s.
- **Objectives:** pass the sign, reach the US-72 strip, reach Town Hall.
- **Result:** haul weight, stops reached and day.
- **New modules:** `web/entrance.js`, `survival_hud.js`, `daynight.js`,
`scavenge.js`, `objectives.js`, `instancing.js`.
- **Debug:** `?inst=1` runs the runtime instancing pass. It cut draw calls from
28,362 to about 1,134 estimated (641 measured at the entrance) but raised
visible triangles to 3.46M, so it is off by default.
- **Not built yet:** needs drain, save, base, AI, night raid, trade, audio cues.

## 1. Pitch

The town goes quiet. A chemical fire upstream cuts the highway and the power.
You are a courier who arrives on a skateboard with a bag and a radio that only
receives.

Each day gives you **two minutes of safe light**. Ride out, search houses and
stores, and get back before dark. Loot builds your base. The base keeps you
alive at night. On day 10 you power a radio beacon and choose: call for rescue,
or stay and make the town yours.

The board is the point. It is the quiet, fast way through a dead town. A car is
faster and carries more, but it is loud and it burns fuel. Speed is how you
reach the far loot before dark.

Tone: dry local humour, not grimdark. The town is the main character. The
threats are people, hunger, night and the dark — not monsters.

## 2. Mechanic mapping

Every system below already exists in `web/game.js` or `index.html`.

| Now | Becomes |
|---|---|
| 2:00 run (`RUN_SECONDS`, `finishRun`) | **Daylight supply run.** The clock is the safe window. Reach the base before 0:00 or lose part of the haul |
| Free skate | **Sandbox.** No needs, no clock, no fail. Keep it unchanged |
| Score | Two numbers: **Style** (reputation and morale) and **salvage** (physical loot). Never spend one number on both |
| Combo x8 (`state.combo`) | **Flow.** Faster searching and better trade prices. A bail drops it |
| Ollie and air time | Vault fences, cars and barricades; cross roof gaps; reach high loot |
| Spin | Show-off move that builds Style near survivors. Not a combat move |
| Grind (rails, ledges) | Silent elevated route, shortcut, roof access, escape line |
| Bail | Injury (a wound), one dropped item, a noise spike, flow reset |
| Photo spots / compare | **Survey points.** One survey per spot reveals the area and its loot on the map |
| Photo mode and Save shot | Camera and album. Optional survey photo that tags one resource node |
| 5 vehicles | **Map access with a trade.** Skate is quiet; bike is efficient; cars are fast, loud and thirsty |
| Riders A/B/C | **Survivors** with a perk and upkeep. Riders D and E already exist as assets |
| Extras toggle | Accessibility switch, unchanged. Add a separate loot highlight option |
| Time of day (`T`) | Real day cycle: Dawn, Noon, Golden, Dusk, Night |
| Minimap | **Fog of war**: streets, loot sites, base, threats |
| Touch pad | Keep the 5 buttons. Add one context **Use** button and one **Bag** button |
| Pause / results / best | **Debrief** and save slots. Best score becomes days survived and best haul |
| Sound (synth, optional) | Add danger cues: shuffling steps, engine, heartbeat. Audio stays optional |
| Traffic and pedestrians | Wanderers and threats on the existing road paths |
| Collision (`pushOut`) | Extend to base walls, gates and barricades |

New systems needed: health and wounds, stamina, hunger and thirst, inventory
with weight, crafting, loot nodes, base building, day/night clock, simple AI,
noise, quests, and a versioned save.

## 3. Core loop and numbers

### The day

1. **Morning (base):** eat, drink, repair, treat wounds, pick a target.
2. **Run (2:00):** ride out, search, avoid or escape danger, return.
3. **Base phase (untimed):** build, craft, trade, train.
4. **Night (short):** a result screen. The first raid is on night 4.
5. Repeat. Win on night 10.

The clock art uses the four lighting presets that already exist: Dawn at 2:00,
Noon at 1:00, Golden at 0:30, Dusk at 0:10. Night is a fifth preset.

At 0:00 you collapse where you stand: keep **50%** of carried loot, lose
**15 health**, and start the next day with **-20 hunger**. Return in time and
all loot is banked.

### Needs

| Need | Range | Drain | Restore | At zero |
|---|---|---|---|---|
| Health | 0–100 | Hits, bails | Meds, sleep | Death |
| Stamina | 0–100 | Ollie 4, grind 3/s, bail 15 | Rest, food | Max speed -30%, ollie -50% |
| Hunger | 0–100 | -20 per day | Meal +40 | -10 health/day, max stamina -20 |
| Thirst | 0–100 | -30 per day | Drink +50 | -10 health/day |
| Wounds | 0–3 | Bail adds 1 | 1 med + 1 day | 3 wounds: the next hit kills |

Needs drain **at day end**, not during the run. The two minutes stay about
skating. Start each run with stamina equal to 50 plus 10 per filled food and
water bar.

### The supply run

- 8–10 searchable containers per zone; each holds 1 item of 1–4 weight.
- Search takes 2 s and makes a noise ring of 25 m. A full noise bar spawns two
  Hollow (the infected).
- Carry: 12 on foot, 18 by bike, 24–30 by car.
- Load penalty: over 10 weight, -3% speed and -1.5% ollie per unit, capped at
  -30% speed and -20% ollie.
- Bail: drop 1 random item, take 1 wound, -8 health, lose flow.
- Flow is the old combo, x1 to x8. Each step gives +10% search speed and +10%
  chit value.

### Map scale (the main balance number)

- Skate top speed is 8 m/s, so 120 s allows about **960 m of travel** with no
  stops.
- A 300 m round trip takes 75 s and leaves 45 s to search. Good.
- A 450 m round trip leaves 8 s. That is a stretch, not a normal run.
- Downtown is about **500 m** from the US-72 strip. A skateboard cannot make
  the round trip in time.
- Bike at 11 m/s makes downtown a 91 s round trip. That is the day-5 unlock.
- Car at 22 m/s opens the school and the north side, 1,000–1,200 m out.

So **speed is map access.** Do not widen the map. Widen the clock only if tests
fail.

### Economy

Seven resources: scrap, wood, food, water, meds, fuel, parts. Parts are rare.

Currency is the **chit**, minted by the survivor camp. One trader at Redrock
Fuel.

| Item | Chits |
|---|---|
| Common loot (sell) | 1–2 |
| Rare loot (sell) | 5–10 |
| Food | 3 |
| Water | 2 |
| Meds | 8 |
| Fuel | 10 |
| Parts | 20 |

- Upkeep: 1 food + 1 water per survivor per day.
- Start with 1 survivor. Add one on day 3 and one on day 7. Cap at 4.
- Prices rise 10% per day after day 6. This pushes the player downtown.
- A good run banks 15 weight. Upkeep costs 2–4, so 6–10 goes to building.
- Faucets: runs, night salvage (2–4 scrap), garden (+2 food/day), rain barrel
  (+2 water/day).
- Sinks: upkeep, repairs (5–10 scrap per raid), fuel, traps, upgrades, trade.

### Progression

**Board tiers (the board is the character):**

1. Stock.
2. Road wheels: 15 scrap, +8% speed.
3. Reinforced deck: 40 scrap + 3 parts, +10% ollie, -1 wound chance.
4. Night rig: 80 scrap + 10 parts + 5 fuel, board light, +20% speed at night,
   +2 carry.

**Survivor skills (pick one every 2 days):** scavenger (+1 item per site),
mechanic (-25% fuel), medic (+50% heal), runner (+10 starting stamina).

**Base tiers:** Camp (start) → Safehouse (20 scrap + 10 wood) → Compound
(60 scrap + 30 wood + 5 parts) → Beacon (100 scrap + 20 parts + 10 fuel).

**Vehicles:** bike day 2; sedan day 5; pickup day 7; SUV day 8. Cars need fuel
and roads. They are fast, loud and thirsty.

### Ten-day curve

| Day | Unlock | Threat | Pressure |
|---|---|---|---|
| 1 | Workbench | 0 | Learn search and return |
| 2 | Bike | 1 walker | First dusk encounter |
| 3 | Safehouse, survivor 2 | 2 | Rain: search 25% slower |
| 4 | Traps | Night raid, 3 | First base defense |
| 5 | Sedan | 4 | Fuel shortage |
| 6 | Compound, downtown | 6 | Trader prices rise |
| 7 | Survivor 3 | 8 | Meds shortage |
| 8 | Pickup, SUV | 10 | Raiders demand a toll |
| 9 | Beacon build | 12 | Storm: no bike, no car |
| 10 | Finale | 20 | Win or lose |

Add one human threat from day 8: **raiders**. They want loot, not bodies. The
player can bribe them, avoid them, or fight them.

### Win and lose

**Win:** power the Beacon and survive night 10.

- Ending A, **Signal:** broadcast and leave in a working vehicle (3 fuel).
- Ending B, **Homestead:** stay. Needs a tier-2 garden, tier-3 walls and 3
  survivors.

**Lose:**

- Health 0 during a run: wake at the base, lose the backpack and one day of
  food.
- Health 0 at the base: death. The save ends.
- Base overrun before night 10: lose half the stock, walls drop one tier, one
  survivor leaves. Rebuild.
- Base overrun on night 10: full loss.

Free Skate never fails and never drains needs.

## 4. Base building — MVP

**One base, not ten.** Fallout 4's many settlements are the classic failure.
Ship one good site. Add small outposts later.

### Site

- Start at a hand-picked yard on the US-72 strip, near the tyre shop and the
  fuel station. It fits vehicles and early loot.
- Later candidates: the Turner Lindsey farm field, the fuel back lot, the Town
  Hall yard. Each needs a visual check; props are not in queryable data.
- **Do not invent `lots.json`.** That file is evidence-checked and still
  unfilled. Base sites belong in a new `data/game/base_sites.json` and are
  labelled as gameplay fiction.
- Store each site as a polygon (8–16 points) with a spawn point, core point,
  tier cap and a screenshot path.
- Claim by standing at the marker and holding `E`.

### Pieces (MVP: 8)

| Piece | Size | Cost | Role |
|---|---|---|---|
| Campfire | 1×1 | wood 5 | Core; light, cook. Also the upgrade point |
| Bedroll | 2×1 | cloth 4 | Save, rest, respawn |
| Stash | 1×1 | wood 6 | 20 storage slots |
| Fence | 2×0.3 | wood 4 | HP 80, blocks |
| Gate | 2×0.3 | wood 6, metal 2 | HP 120, opens with `E` |
| Workbench | 2×1 | wood 8, metal 4 | Craft and repair |
| Water collector | 1×1 | cloth 3, metal 2 | +2 water per rainy day |
| Garden plot | 2×2 | wood 4 | Food over 2 days |

**Later:** board rack, barricade, watchtower, spike strip, alarm, floodlight,
rain barrel, fuel tank, solar panel, trader stall, survivor tent, wall upgrades.

### Grid and placement rules

- 2.0 m grid local to the site origin. Rotate in 90° steps. No free placement
  and no terrain edit.
- Ghost piece follows the ground point. Green is valid, red is blocked, and the
  HUD gives a short reason ("Too close to the road").
- Checks: all corners inside the site polygon; centreline distance > 8 m;
  > 3 m from a building box; not in water; height range across the footprint
  ≤ 0.6 m; no overlap; the player is not standing in it.
- Place at the lowest corner and add a buried skirt. Reject steep cells.
- Input: `B` toggles build mode and pauses the survival clock. Number keys pick
  a piece, `Q`/`E` rotate, click or tap places, `X` removes and refunds 50%,
  `Esc` exits.
- Touch: Build button, palette, Place, Rotate, Remove.
- Rebuild one merged geometry per material on each change. Cap at 64 pieces,
  about 5 draw calls.
- Collision: a separate rectangle list, tested after `pushOut()`. Do not append
  base pieces to `town.buildings`; `mergeBlenderCollision()` rewrites it.
- Save only piece type, cell, rotation and HP. Rebuild meshes on load.

### Tiers

- **Tier 0 Camp:** campfire, bedroll, stash, fence, gate.
- **Tier 1 Safehouse:** workbench, water collector, garden, board rack,
  barricade.
- **Tier 2 Compound:** watchtower, spike strip, alarm, garage pad, rain barrel,
  fuel tank.
- **Tier 3 Settlement:** trader stall, survivor tent, solar, larger farm, wall
  upgrade.

The campfire is the upgrade point: stand there, hold `E`, pay the cost. Each
tier unlocks pieces and raises the storage cap. MVP ships tiers 0–1 only.

### What feeds the base

Loot tables key off the real businesses in `data/world/businesses.json`:

| Resource | Sources |
|---|---|
| Wood | Fences, sheds, pallets, marked trees |
| Metal and scrap | Parked cars, Ridgeline Auto Parts, storage units, poles, fuel stations |
| Cloth | Houses, school, church, library |
| Food | Gardens, Pinewood Outlet, the restaurants |
| Water | Fuel stations, houses, library; the collector makes it renewable |
| Meds | Shoals Family Dental, school, church first aid |
| Fuel | Redrock Fuel, Hometown Fuel, Bluebird Fuel, parked cars |
| Parts and electronics | Auto parts stores, storage units, school, Town Hall radio |
| Blueprints | Town Hall, library, school, storage units |

Vehicle trade: skate quiet and low carry; bike medium; car high carry, loud,
burns fuel. Noise raises **heat**, and heat raises raid size.

### Night attacks

- Trigger: night 4 in the MVP, then every third night or when heat crosses a
  threshold.
- Raiders: 3 in the MVP. Spawn about 40 m out on the nearest road and steer to
  the gate. No navmesh needed.
- Gate closed: they attack the gate (HP 120). Gate open: they walk to the stash
  and steal one item every 1.5 s.
- Walls block. A destroyed piece becomes rubble with a half-cost repair.
- The player swings the board with `E` (25 damage, 2.2 m range) and holds `E`
  at a damaged piece to repair with wood and metal.
- Player has 100 HP. At 0 they wake at the bedroll and lose carried loot, not
  the base.
- Show a defense score before night ("3 raiders, strength 90"), so the player
  can repair or run.
- Dawn report: damage, stolen goods, raiders down, repair cost. No total wipe.
- Threat comes from **noise**, not stored loot. Loud actions add heat; heat
  decays 5 per day. Raid chance equals current heat, and defense reduces
  damage, not the chance.

### MVP acceptance checks

1. Place and remove every piece; reload restores the exact layout.
2. A wall blocks the player and vehicles; an open gate lets them through.
3. Invalid ground shows red and refuses placement with a reason.
4. The base adds no more than about 5 draw calls.
5. The night-4 raid damages the gate, can steal from the stash, and ends with a
   correct report.
6. If `base_sites.json` is missing, survival mode says so in the HUD and the
   skate game still loads.

## 5. Map, factions and quests

The real town becomes the survival map. Game names are original, as the
copyright rules require. Public place names stay real.

15 points of interest:

1. **The Ledger** — Town Hall. Ration cards, town keys, first workshop.
2. **The Vault** — Cypress Savings Bank. Trader camp; grind the drive-through
   canopy.
3. **The Archive** — public library. Maps, manuals, radio plans; reveals fog.
4. **The Gym** — Lauderdale County High School. Largest shelter; roof mast is
   the endgame goal.
5. **The Diamond** — sports complex. Market, convoy stop, night arena.
6. **First Light** — First Community Church. Neutral ground and medics.
7. **The Strip** — US-72 shops, kitchens, tyres and tools. Main scavenge run.
8. **Redrock Fuel** — fuel depot; underground tanks, fire hazard.
9. **The Lockers** — storage units; random loot behind many identical doors.
10. **The Broken Span** — collapsed US-72 bridge; grind the guardrail; cars
    cannot pass.
11. **North Gate** — County 92 bridge; the Remnant checkpoint.
12. **The Long Mile** — Turner Lindsey; farmhouses, sheds, wells.
13. **The Orchard** — farm cooperative; food, seeds, hand pump.
14. **The Shallows** — lake edge; water, fish, night raids.
15. **The Stones** — cemetery; quiet loot and story beats.

Four factions:

- **The Remnant** — holds Town Hall. Goal: restore order with walls and ration
  cards.
- **The Spokes** — couriers and skaters at the sports complex. Goal: keep every
  road open and every gate unlocked.
- **The Vault** — traders at the bank. Goal: own the water and fuel trade.
- **The Choir of the Shallows** — lakeside survivors. Goal: let the water take
  the town. Main hostile faction.

Eight quests, all using skate traversal:

1. **First Light Run** — grind a guardrail, ollie two cars, deliver medicine
   before dark. Teaches the loop.
2. **Rooftop Relay** — chain roof gaps across the strip to plant a radio relay.
3. **The Long Mile** — race a Spokes courier down Turner Lindsey; no combat.
4. **Dry Creek** — grind a culvert rail to reach the water pump.
5. **Vault Job** — grind the bank canopy and leave without touching the ground
   floor.
6. **North Gate** — ollie the barricade gap, plant charges, hold the checkpoint
   at night.
7. **The Diamond Deal** — escort a convoy; choose to protect it or take the
   fuel.
8. **Home Lot** — claim a yard, build the first walls, survive the first night.

Endgame: **Signal Fire** — power the school mast from the fuel depot, hold the
roof, and call outside.

Photo spots become survey points: spots 1–7 on Turner Lindsey are rural
surveys; spots 8–10 on the strip and Wheeler Street are scavenge landmarks.
Fix the known spot errors before they become gameplay markers.

## 6. Technical plan

### Performance comes first

The shipped map is one 28 MB GLB with **7,413 draw calls, 2.57M triangles and
28,362 mesh nodes**. Survival adds base pieces and AI on top. Phase 0 is the
gate; do not add gameplay before it.

1. **Runtime instancing pass (no Blender).** Group mesh nodes by geometry and
   material and replace each group with one `InstancedMesh`. Five repeated
   meshes cover 8,706 of 10,191 nodes. Expect 7,400 → about 1,100–1,500 calls
   with no visual change.
2. **Source merge in Blender.** Bake colour to vertex colours; merge opaque
   static geometry by 250 m tile into four material classes; decimate repeated
   foliage; re-encode the 6.86 MB grass texture to 1024 WebP. Target 250–450
   calls per view.
3. **Tile streaming only if needed.** 250 m tiles, 5×5 ring, load at 600 m and
   unload at 750 m. Budget per tile: <150k triangles, <150 calls, <2 MB.
4. **Collision stays cheap.** Keep OSM footprints and Blender rectangles. Add a
   spatial hash and capsules for props, trees and base pieces. Never raycast the
   2.3M-triangle render mesh.
5. **Fix the clock.** `frame()` caps `dt` at 0.05 s, so a wall clock would end
   the day before a slow device can ride the route. A survival day must use
   simulation time; the 2:00 score run uses real elapsed time. Fix this before
   any day/night system.

Targets: spawn view under 600 calls and 900k triangles on desktop; under 350
calls and 500k triangles on phone; map download under 12 MB; first playable
frame under 8 s on 4G.

### Save

One versioned profile, `rsw.save.v1`:

```
{v, worldSeed, createdAt, updatedAt, day, clock, mode,
 player:{x,y,z,h,type,rider,hp,hunger,thirst,stamina},
 inventory, base:{siteId,pieces[],stores}, survivors[],
 quests, flags, settings}
```

- Migrate old `rsw.best` and `rsw.rider` into the profile on first load. Leave
  the old keys for old builds.
- Write to `rsw.save.v1.bak` first, then the main key. Load the backup on a
  parse failure; start a new game with a HUD message on a second failure.
- Autosave on base change, pause, day end, `visibilitychange`, and every 20 s.
  Store the last grounded position, not mid-air.
- "New game" clears the profile only, after a confirm.
- Round positions to cm and use short keys. 400 base pieces is about 40–60 KB,
  well inside the quota. Move to IndexedDB only if the save grows.

### Entity budget

| Group | Active | Cost |
|---|---|---|
| Hollow near | 30 | ~700 triangles each: 21k tris, 30 calls |
| Hollow far | 100 | Instanced billboards: 1 call |
| Survivors | 6 | Reuse rider rigs A–E, 2 calls each |
| Traffic | 6 cars + static wrecks | 6 calls + 1 instanced wreck call |
| Loot props | 150 | Instanced: 1–3 calls |
| Base pieces | 400 cap | Merged per material per 25 m cell: 6–10 calls |
| **Total added** | | **<100 calls, <120k triangles** |

AI ticks at 10 Hz with a time-sliced queue. Animation mixers update every frame
only within 40 m; beyond that, 5 Hz. Skinned meshes only for near actors.

### Input and audio

Keyboard: WASD/arrows, Space, P/Esc, R, M, F, T, 1–8 already exist. Add `E`
interact, `Tab` inventory, `B` build, `Q` rotate, `Esc` cancel. Do not use `M`
for the map; it is mute. Use `N` or put the map on `Tab`.

Touch: keep the five-button pad. Add one contextual **Use** button and one
**Bag** button. Build mode is tap to place, drag to rotate, with a confirm
button. No more than two new on-screen buttons.

Audio: extend the existing synth graph. Add master, sfx, ambience and music
buses. Cap at 16 one-shots and 4 loops. Use a panner for at most 8 nearby
sources with distance low-pass. Tie ambience to the five lighting presets. No
downloaded audio; the repo stays licence-clean.

### Rules this plan must respect

- No Google, Bing, Apple or Esri imagery. No ripped assets, no brand logos, no
  mural copies.
- Original game names and marks for businesses. Real public place names are
  allowed.
- Gameplay fiction goes in `data/game/` or `web/`, never in evidence-checked
  `data/world/`.
- Keep the game playable with no console: every failure goes to the HUD.
- Audio is always optional.

## 7. Phases

Rough sizes for one developer. They are estimates, not commitments.

| Phase | Scope | Size |
|---|---|---|
| 0. Stabilise | Wall-clock timer and FPS, runtime instancing, source merge, collision hash, quality settings, save skeleton | 5–8 dev-days |
| 1. Survival shell | Day clock from time of day, needs, inventory, loot nodes, HUD, death and run end | 4–6 days |
| 2. Base camp | One site, grid, 8 pieces, storage, crafting, save/load, touch build UI | 7–10 days |
| 3. Night threats | Simple AI, noise director, spawn rings, evade and shove, barricades, night wave | 6–9 days |
| 4. People | Survivors A–E, trade, photo-spot quests, faction reputation, light dialogue | 6–8 days |
| 5. Content pass | Loot tables, POIs, vehicle fuel and repair, weather, audio, balance, onboarding, phone pass | 10–15 days |

Total: **38–56 dev-days.** Phase 0 is the gate. The first playable survival
slice is Phase 1 plus a stub base.

## 8. Risks

1. **Performance ceiling.** Base pieces and AI multiply an already heavy scene.
   The auto-quality governor only lowers pixel ratio and shadows; it cannot
   save 7,400 draw calls.
2. **Pace clash.** Skate is fast and arcade; survival is slow and careful. The
   clock and the load penalty are the bridge. Prototype one "ride out, loot,
   return" loop before building the base.
3. **One-file monolith.** `game.js` is 4,349 lines and all state is transient.
   Put the base in `web/base.js` and define the save format before content.
4. **Map reality rules.** Base plots need real, checked ground. Do not fake
   `lots.json` or place bases inside buildings. Fix the photo spot errors before
   spots become markers.
5. **Phone UI and save integrity.** Survival adds inventory, crafting, building
   and roster screens. Keep the HUD simple and test on a real phone.
6. **Scope.** Fallout is a tone reference, not a feature list. No interiors, no
   dialogue trees, no gun system, no multiple settlements in the first cut.
7. **Art pass.** The town is sun-bleached and cheerful. Decay, overgrowth and
   fog must be original work and must not break the map's accuracy rules.
8. **Offline attacks.** Do not simulate raids while the player is away. Show a
   report and let them rebuild.

## 9. Out of scope for the first cut

Interiors, multiple base sites, survivor romance or deep dialogue, guns, a
skill tree, weather damage, co-op, leaderboards, and any use of Fallout names or
assets.

## 10. Suggested first move

After the open decisions are made: run a **Phase 0 spike**. Fix the clock and
FPS readout, add the runtime instancing pass, and measure the spawn view. That
one measurement decides whether the rest of this plan is realistic.

No game code has changed. This is a plan.
