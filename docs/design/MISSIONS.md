# Missions — main and side jobs in the survival sandbox

Status: **design only.** This document changes no game code.
Written 2026-12-18 on branch `docs/missions-design`.

Read first: `docs/SURVIVAL_DESIGN.md`, `docs/OBJECTIVES_DAYGATING_SPEC.md`,
`docs/SURVIVAL_PACING_AUDIT.md`, `docs/PHOTO_CHALLENGE_SPEC.md`,
`docs/LANDMARKS_BLUEPRINT_POIS.md`, `docs/LOOT_AND_BASE_DESIGN.md`.

Where this plan and `docs/LOOT_AND_BASE_DESIGN.md` differ, the newer loot and
base doc wins. This plan does not add walk-in interiors, bag weight, fuel as a
stock item, or walking raider figures.

## 1. Goal

The sandbox is the game. Missions are invitations, not gates.

1. The player can always free roam, loot, build and survive.
2. No mission blocks the base loop.
3. A mission gives a reason to go to a place, use a tool, or take a risk.
4. Every mission fits one daylight window, or clearly says it runs over more
   than one day.
5. The player never has to finish a mission to keep the save.

The tone stays dry and local. The town is the main character. Missions point at
the town, not at a long list of chores.

## 2. Mission types

| Type | What it is | Who starts it | When it ends |
|---|---|---|---|
| **Story** | One main line across the ten days. Ends at the Beacon choice. | Giver on the radio at dawn, or a giver marker at a point of interest (POI). | Accepted, one at a time. Does not expire. |
| **Side** | Named jobs from a giver or faction. Each job has a short story. | Giver marker on the phone map. | Accepted side jobs stay open. No timer after accept. |
| **World event** | A short thing that happens in the town now. A raider toll, a dropped crate, a Dusk market. | No accept. It appears on the map and starts when the player enters the ring. | At Dusk, or when the event timer ends. |
| **Daily** | One small job card for today. | Phone at dawn. | At the next dawn. |

Story missions are the spine. Side missions are the body. World events and
dailies keep the map alive without filling the mission log.

## 3. How many are active at once

| Slot | Limit | Notes |
|---|---|---|
| Tracked mission | 1 | One pin on the map and one arrow. |
| Accepted story | 1 | The current story step. |
| Accepted side | 1 | One job on the clock. |
| World event | 1 at a time, max 2 on the map | No accept. Join by entering the ring. |
| Daily card | 1 | Shown on the phone, not on the map until tracked. |

Rules:

- Accept one story and one side together. The player still has one tracked
  pin. The tracked pin can be switched with one tap.
- A side job waits while a story is tracked. It does not expire.
- A new side offer appears only when the accepted side slot is free.
- The phone map shows at most these pins: tracked, accepted, one story offer,
  two side offers, the daily card and up to two world events. No more.
- The HUD shows one line: the tracked step and the distance.

## 4. The three mission families

Side work comes from three families. Each family has two job shapes. All three
families share the same phone card and reward rules.

| Family | Job shapes | What the player does | Why it repeats |
|---|---|---|---|
| **Haul & Sight** | Supply run, photo survey | Carry a small load to a place, or visit survey points and compare them. | Places change. Routes change. Weather and the clock change the same run. |
| **Threat & Trail** | Raider track, base defense contract | Follow a raider trail, or promise to hold the base through a raid night. | Raid nights, heat and raider camps move. The player chooses the risk. |
| **Rescue & Recovery** | Doorstep rescue, lost-cache recovery | Bring a person home, or find a stolen or lost cache. | New people appear, and raids steal from the base. |

### Job shapes

1. **Supply run.** Take 1 to 3 stock items from place A to place B in one day.
   The load can slow the board, add noise, or break on a bail. The job names a
   giver, a pickup and a drop.
2. **Photo survey.** Visit 2 or 3 photo stations. Tap Compare at each, or just
   arrive when the job says "arrive". The job clears map fog and tags one cache
   or one road.
3. **Raider track.** Follow tracks from a start point to a camp or a toll point.
   Tracks show late in the day. Finish unseen for the full pay.
4. **Base defense contract.** Take the job before Dusk on a raid night. Keep a
   closed door or gate and repair one barrier. The raid still resolves as the
   current simple raid. The contract only adds a goal and a pay.
5. **Doorstep rescue.** Reach a trapped survivor, open the cache or door
   quietly, and walk them to the nearest claimed base or safe POI.
6. **Lost-cache recovery.** A raid, a wreck or a bail lost a crate. Find it,
   carry it back, and keep what the giver does not claim.

### Why these do not feel like chores

- **No checklist.** The player takes one job at a time. There is no daily list
  to clear and no streak to keep.
- **No penalty for "no".** Ignoring a side job costs nothing. The offer rotates
  at the next dawn.
- **One family bonus at a time.** Each dawn picks one bonus family, for example
  "Haul & Sight pays +1 Cloth today". The player can take it or leave it.
- **Small repeat pay, big one-time pay.** The first time a family job is done,
  it pays a real unlock. Later jobs from the same shape pay stock and standing.
- **Repeat pay is capped.** Each family pays repeat stock at most twice per
  dawn. A third run that day pays only standing and map notes.
- **The job changes.** Pickup, drop, time of day, noise and the twist are
  picked from a table with the day as the seed. The same place can be a quiet
  run at Noon and a loud run at Dusk.
- **No job asks for the same route twice in a row.** The next offer cannot
  reuse the last job's pickup and drop pair.

## 5. How a mission starts and shows on the phone map

The phone is the mission board. It opens from the HUD as a Map tab. One tap
opens the map. Buttons are at least 44 px. The map uses the same fog and pins
as the minimap.

### On the phone map

- **Story pin:** a diamond. It shows when the current story step is ready.
  One tap opens the card: title, giver, place, clock note, reward and one
  button, **Track** or **Start**.
- **Side pin:** a circle. The map shows the two nearest offers and their
  givers. A locked card is grey and says why: "Needs a bike", "Day 4", or
  "Needs the Vault key".
- **Daily card:** at the top of the map. One card for today. **Track** pins
  it. It is gone at the next dawn.
- **World event:** a ring with a short label, for example "Raider toll, US-72".
  The card says what happens and when it ends. There is no Accept button.
  Ride into the ring to start.
- **Tracked mission:** one bright pin, one line on the map, and one arrow on
  the HUD. The arrow shows distance in metres and the ride time on the
  current vehicle. No other pin gets an arrow.

### How a job starts

| Type | Accept | Start | Stop |
|---|---|---|---|
| Story | At dawn on the radio, or at the giver's POI. One tap on **Accept**. | Ride to the start ring and tap **Use**. | Finish the last step, fail, or tap **Abandon** on the phone. |
| Side | At the giver pin or on the phone. One tap on **Accept**. | Same as story: ride to the start ring and tap **Use**. | Finish, fail, or **Abandon**. Abandon frees the slot with no cost. |
| Daily | Phone card. **Track** only. | Ride to the start ring and tap **Use**. | Finish by Dusk, or the card expires at dawn. |
| World event | No accept. | Enter the ring. | Finish, leave the ring for 30 s, or the event timer ends. |

Rules for the map:

- One mission runs at a time. The tracked mission steps are the only objective
  line on the HUD. An accepted side job waits its turn.
- A mission marker has a radius of 18 to 30 m. It is visible as a ring on the
  ground when the player is within 60 m.
- Mission markers never cover a base lot, a cache marker or the player's own
  pin. If two markers overlap, the tracked one wins.
- The day clock never pauses for a mission. Dusk is the common deadline. Show
  the Dusk warning at 75% and the fail warning at night start, 80%.
- No mission opens an interior. Search steps use door, store or shed caches.
  Reach steps use the POI ring.

## 6. Gating by day and gear

A gate is a rule that decides when the offer shows. A gate never blocks free
roam. The player can still ride anywhere, loot anything and build anything.

### What can be a gate

| Gate | Used for | Shown as |
|---|---|---|
| `dayMin` | Story chapters and the day curve | "Day 4" |
| `after` | The prior story mission id | "Finish The Ledger first" |
| `vehicle` | Bike, car, pickup, SUV | "Needs a bike" |
| `key` | Vault key, lockers key, stones key | "Needs the Vault key" |
| `baseTier` | Safehouse or Compound jobs | "Needs a Safehouse" |
| `stock` | Bring 2 Parts, bring 3 Wood | "Needs 2 Parts" |
| `flag` | A prior side job, a rescued survivor, a survey done | "Needs the Orchard pump" |

Use the lowest gate that does the job. Do not stack gates without a reason.

### Day and gear curve

| Day | Opens | Mission effect |
|---|---|---|
| 1 | Skate, Town Hall chain, First Light | Story 1 and quiet supply runs. |
| 2 | Bike | Far side jobs inside the day clock. |
| 4 | First raid night | Base defense contracts open. |
| 5 | Car, downtown POIs, Vault key | Downtown story and Vault jobs. |
| 7 | Pickup | Broken Span and far wreck jobs. |
| 8 | SUV, North Gate | North Gate story and long trail jobs. |
| 10 | Beacon ready | Story finale. |

### Rules that protect freedom

1. **At least two side offers always use gear the player has today.** Check
   every dawn. If fewer than two fit, add a basic Haul & Sight offer.
2. **A gear gate opens early if the player gets the gear early.** A player who
   finds the Vault key on Day 3 can open the Vault job on Day 3. The day gate
   is always the fallback.
3. **A story mission never needs a vehicle that unlocks later than its day.**
   If a story needs a car, the gate is Day 5 and the car opens on Day 5.
4. **No mission reward is needed to start the base loop.** Wood, Metal, Cloth,
   Food and Water still come first from caches.
5. **Locked cards stay visible.** The player can see what comes next, with a
   short reason. Grey is not a tease and not a purchase prompt.

## 7. Rewards that matter

Do not pay only score, combo or a chit pile. Rewards change what the player
can do or where they can go.

| Reward | Example | Why it matters |
|---|---|---|
| **Map** | Clear fog over the strip. Tag a rare cache. Mark the next raider camp. | Saves time in a 2:00 or 3:30 day. |
| **Access** | Open North Gate. Grant the Vault key. Open the Orchard water gate. | Opens a place, not a menu. |
| **Base** | Extra 1 Water per dawn. Repair a barrier free once. Unlock a planned piece. | Feeds the base loop. |
| **Gear** | Early bike or car. A board speed part. A repair kit. | Widens the safe radius. |
| **People** | Rescue a survivor. Raise standing with a faction. | Adds a helper or a better price. |
| **Stock** | 2 Parts, 3 Cloth, 5 Wood + 5 Metal. | Pays for the next build without a grind. |

Rules:

- **First-time story pay is unique.** A story reward is never sold as a repeat.
- **First-time family pay is an unlock.** Each job shape pays one real unlock
  once. After that it pays stock and standing.
- **Repeat pay is small and capped.** At most two stock pays per family per
  dawn. This stops a job from becoming a better loot run than looting.
- **Parts stay rare.** Give Parts as a reward only for a job that already
  asks for travel, risk or a survey. Never as a quick daily.
- **No reward is lost on a failed retry.** Missed daily and world event bonuses
  are the only rewards that can pass by.
- **Chits are for traders.** If the trader is not built, a chit reward stays
  in the data and the card shows the stock part of the pay only.

## 8. Failure and retry

### Fail triggers

| Trigger | Applies to | Note |
|---|---|---|
| Night starts (0.8 of the day) | All timed steps | The normal night and swarm rules still apply. |
| Health reaches 0 | All | Normal collapse rules apply. No extra mission loss. |
| The carried load is lost | Supply run, rescue | A bail or a drop can lose the load. |
| The survivor dies or is left behind | Doorstep rescue | The job fails, the survivor is not lost forever. |
| The gate or door is open at nightfall | Base defense contract | The raid resolves as normal. The contract pays half or nothing. |
| The player leaves the event ring for 30 s | World event | The event closes at its timer. |
| The player taps Abandon | Accepted jobs | No cost. Frees the slot. |

### What a fail costs

- **Story:** nothing but time. The mission stays at the last completed step.
  The player can retry on the next dawn, or later. No stock is taken. No
  unlock is lost.
- **Side:** one retry at the last checkpoint on the same day if the fail was
  not nightfall. After nightfall, retry on the next dawn. The offer does not
  disappear for good; the same job returns to the pool after one dawn.
- **Daily:** no retry. A new card comes at dawn.
- **World event:** no retry. It ends when its timer ends.

### Retry rules

1. **One tap on the fail card: Retry or Later.** Retry puts the player at the
   last step's start, with the mission clock reset to the current day. Later
   keeps the job accepted and closes the card.
2. **No save-scum.** A retry does not re-roll loot or rewards. Mission caches
   and the reward are fixed when the job starts.
3. **Night is never skipped.** If the fail came from nightfall, the player
   wakes at the base under the current survival rule, then retries next dawn.
4. **Story never soft-locks.** If a story step needs 2 Parts and the player
   spends them, the giver gives a small fallback cache with 1 Part. A story
   job cannot be stranded by an empty stock.
5. **Failure goes to the HUD.** A short line says why the job failed. Audio
   stays optional.

## 9. Ten example missions

Locations are the real Rogersville places and the game POIs in
`data/game/pois.json` and `data/photo_spots.json`. Business names follow the
game names in `data/world/businesses.json`.

### Story missions

#### 1. First Light Run — Story, Day 1

- **Giver:** Chapel keeper at First Light Chapel (POI `first_light`,
  US-72 strip).
- **Place:** Shoals Family Dental store cache on the US-72 strip, then First
  Light Chapel.
- **Goal:** Search one store cache on the strip for 1 Cloth and bring it to
  the chapel before Dusk. Carry it yourself; a drop fails the step.
- **Twist:** The first cache is on a store front, so the search makes a 25 m
  noise ring. The chapel door only answers to a clean delivery. A bail after
  the search means going back to the cache.
- **Reward:** First Light becomes a rest stop (one free heal each dawn while
  it is not raided). Strip map reveal. 2 Cloth.
- **Mechanic it teaches:** One-tap search, noise rings, Dusk deadline, and the
  difference between a quiet yard crate and a loud store cache.

#### 2. The Ledger — Story, Day 2

- **Giver:** Town clerk at The Ledger (Rogersville Town Hall, Wheeler Street).
- **Place:** Rogersville Town Hall, Wheeler Street, and the storefront strip
  next door.
- **Goal:** Find the ration card in the Town Hall door cache and raise the
  survey flag at photo spot 10 before Dusk.
- **Twist:** The Town Hall cache is empty. The cards are in the store cache
  next door, which is louder and takes the only spare seconds you have. Stamp
  the photo spot after, not before; the compare view does not pause the day.
- **Reward:** Downtown map reveal. 1 spare key for a nearby cache. Town Hall
  becomes a story radio point.
- **Mechanic it teaches:** Survey and map reveal, loud versus quiet loot, and
  the danger of reading the map while the clock runs.

#### 3. Dry Creek — Story, Day 4

- **Giver:** Orchard keeper at Orchard Co-op on Turner Lindsey Road.
- **Place:** Orchard Co-op hand pump, over First Creek.
- **Goal:** Bring 2 Parts to the co-op pump. Then grind the creek rail to open
  the water gate.
- **Twist:** The co-op has no Parts in its shed loot. Parts come from a Rare
  store or shed bundle, so the job starts as a prep run unless you kept two.
  The creek rail is the only dry line to the gate. A bail drops you in the
  water and costs time.
- **Reward:** The water collector at your base adds +1 Water at every dawn
  while the pump stays open. 2 Food. Co-op map reveal.
- **Mechanic it teaches:** Saving rare Parts, grinding as a route tool, and
  the dawn water payment.

#### 4. North Gate — Story, Day 8

- **Giver:** Remnant sergeant at North Gate (County 92 bridge).
- **Place:** North Gate and the County 92 bridge barricade.
- **Goal:** Ollie the barricade gap, close the North Gate gate, and keep a
  barrier repaired until nightfall.
- **Twist:** If this night is a raid night, the raid hits the checkpoint gate
  first. A stolen or broken gate cuts the pay in half. A car cannot cross the
  gap, so bring the pickup only to the road end and ride the board in.
- **Reward:** North Gate open as a north route. Remnant ally. 3 Metal, and one
  free barrier repair at your base.
- **Mechanic it teaches:** Ollie for gaps, vehicle limits, barrier HP, and
  raid timing.

#### 5. Signal Fire — Story, Day 10

- **Giver:** Town clerk on the Town Hall radio.
- **Place:** Lakeview Lockers on US-72, then Lauderdale County High School
  (The Old Gym) roof mast.
- **Goal:** Carry 4 Parts and 4 Metal to the school mast and raise the Beacon.
  Then choose: call for rescue (Signal) or stay and hold the town (Homestead).
- **Twist:** The lockers need the lockers key. The load is heavy: the day is
  2:00 and a slow board will not make the full trip with a detour. Parts that
  reach the school stay there if Dusk catches you. The raid on night 10 still
  happens.
- **Reward:** The ending choice. A save mark for the chosen ending. The save
  can continue in Free Skate.
- **Mechanic it teaches:** Long-haul planning, key access, load speed, and the
  final base defense.

### Side missions

#### 6. The Long Mile Haul — Side, Haul & Sight (supply run), Day 2

- **Giver:** Spokes rider at Long Mile Yard (1205 Turner Lindsey Road).
- **Place:** Long Mile Yard to North Gate, down Turner Lindsey Road.
- **Goal:** Carry 2 Parts and 2 Food from the 1205 yard to North Gate in one
  day.
- **Twist:** A second Spokes rider takes the same job. Arrive first for a
  bonus. You can skip the race: the load still pays if you arrive before Dusk.
  Racing raises search noise and pushes you into the Hollows at the north end.
- **Reward:** 3 Metal. Spokes standing. First completion: road wheels (+8%
  board speed).
- **Mechanic it teaches:** Route plan with a load, and choosing between a race
  and a safe delivery.

#### 7. Picture the Strip — Side, Haul & Sight (photo survey), Day 1

- **Giver:** Archivist at Rogersville Public Library (The Archive).
- **Place:** Photo spots 8, 9 and 10: US-72 strip at 16060 AL-2, the Redrock
  fuel forecourt, and Wheeler Street at Town Hall.
- **Goal:** Visit all three spots in one day and take a compare stamp at each.
- **Twist:** Spot 9 sits on the Redrock forecourt, which has a fire and toxin
  hazard. A store cache at spot 8 is loud. Survey first, loot later, or loot
  early and risk the ring.
- **Reward:** Strip fog cleared. One nearby store cache tagged on the map. 3
  Metal on first completion.
- **Mechanic it teaches:** Photo spots as survey points, map fog, and reading
  hazards before searching.

#### 8. Cold Trail — Side, Threat & Trail (raider track), Day 4

- **Giver:** Spokes lookout at Diamond Field (Rogersville Sports Complex).
- **Place:** A trail from Coleman Drive along Turner Lindsey Road to a raider
  camp near the 1295 houses, then back to your base.
- **Goal:** Pick up the tracks at Dusk, follow them to the camp, and return to
  your base unseen.
- **Twist:** The tracks only show at Dusk. The camp is a ring, not a fight.
  Searching near the camp raises noise and adds heat. If you finish, the next
  raider toll is cancelled and the camp is marked on the map.
- **Reward:** Raider camp pin. Raid warning one dawn earlier. 2 Metal. Spokes
  standing.
- **Mechanic it teaches:** Dusk timing, quiet movement, heat, and raid prep.

#### 9. Doorstep Rescue — Side, Rescue & Recovery (rescue), Day 3

- **Giver:** A trapped survivor at 1295 Turner Lindsey Road (Coleman Drive).
- **Place:** The 1295 house porch cache, then the nearest claimed base or
  First Light Chapel.
- **Goal:** Reach the porch, open the cache quietly, and bring the survivor to
  the safe point before night.
- **Twist:** The survivor cannot ride and makes noise every 8 m. Hollows
  inside that ring follow. You can park the survivor in a fenced yard, clear
  the road, and come back. The survivor waits for you.
- **Reward:** +1 survivor at your base (up to the cap). 3 Cloth. First
  completion unlocks rescue jobs in the family pool.
- **Mechanic it teaches:** Escort and noise, the base survivor cap, and dawn
  upkeep.

#### 10. Night Contract — Side, Threat & Trail (base defense), Day 4

- **Giver:** Trader at Redrock Fuel.
- **Place:** The player's claimed base lot.
- **Goal:** Accept the contract before Dusk on a raid night. Have a closed door
  or gate, and repair one barrier before nightfall.
- **Twist:** The full pay needs no barrier destroyed. Raiders hit the closed
  door or gate first, so a cheap fence is not enough. A damaged barrier can be
  repaired at half cost. If the raid breaks through, the contract pays half and
  the normal raid result stands.
- **Reward:** 25 chits (or 3 Metal if no trader yet) and 1 Part on full pay.
  Half pay on a breach. First completion unlocks a free repair on the next
  raid night.
- **Mechanic it teaches:** Door and gate HP, repair cost, and the Golden and
  Dusk raid warnings.

## 10. Mission data shape

Definitions live in `data/game/missions.json` as gameplay fiction, never in
`data/world/`. Use POI ids from `data/game/pois.json` and photo spot numbers
from `data/photo_spots.json`. Do not copy coordinates by hand unless the
mission anchors to a loot cache, a door or a photo station. The code reads one
schema and one mission engine. No mission logic lives in data.

### Example record

```json
{
  "schema": 1,
  "id": "story_first_light",
  "kind": "story",
  "family": null,
  "title": "First Light Run",
  "summary": "Bring cloth to the chapel before Dusk.",
  "giver": { "name": "Chapel keeper", "poi": "first_light", "faction": "chapel" },
  "place": { "poi": "strip", "x": 2081, "y": -2598, "radius": 25 },
  "gate": {
    "dayMin": 1,
    "dayMax": null,
    "after": [],
    "vehicle": null,
    "key": null,
    "baseTier": 0,
    "stock": {},
    "flag": null
  },
  "start": { "how": "accept_then_go", "x": 2180, "y": -2650, "radius": 20 },
  "steps": [
    {
      "id": "search_cloth",
      "type": "search",
      "target": "store",
      "x": 2098,
      "y": -2604,
      "radius": 3,
      "carry": { "cloth": 1 },
      "text": "Search a store cache on the strip"
    },
    {
      "id": "deliver",
      "type": "reach",
      "target": "first_light",
      "radius": 22,
      "text": "Bring the cloth to First Light before Dusk"
    }
  ],
  "twist": {
    "at": "search_cloth",
    "type": "noise_radius_add",
    "value": 10,
    "text": "The store cache makes more noise than a yard crate."
  },
  "fail": [
    { "type": "night" },
    { "type": "hp_zero" },
    { "type": "carry_lost", "step": "search_cloth" }
  ],
  "retry": { "mode": "checkpoint", "cost": {}, "dayDelay": 1 },
  "reward": {
    "stock": { "cloth": 2 },
    "flags": ["first_light_rest"],
    "survey": ["strip"],
    "rep": { "chapel": 1 }
  },
  "map": {
    "icon": "diamond",
    "show": "offer",
    "tracked": true,
    "unlockText": "Day 1"
  },
  "repeat": null
}
```

### Field rules

| Field | Rule |
|---|---|
| `id` | Stable. Never reuse an old id for a new job. |
| `kind` | `story`, `side`, `world` or `daily`. |
| `family` | `haul_sight`, `threat_trail` or `rescue_recovery` for sides. |
| `giver` | Name, POI and faction. A giver can be a radio voice with no marker. |
| `place` | POI plus a radius. A mission may list 1 to 3 places in `steps`. |
| `gate` | Every field is optional. All listed fields must pass. `unlockText` says why in 2 to 5 words. |
| `start` | Where the start ring sits and how the job starts: `accept_then_go`, `at_giver`, `event_ring` or `daily_card`. |
| `steps` | Ordered. Each step has an `id`, `type`, target, position and short text. Types: `reach`, `search`, `carry`, `visit_spot`, `grind`, `ollie_gap`, `repair_barrier`, `close_door`, `escort`, `survive_dusk`. |
| `twist` | One twist at most. No twist is fine. Text is one short line on the card. |
| `fail` | A list of fail types. `night` is the default deadline for timed jobs. |
| `retry` | `checkpoint` is the only retry in version 1. `dayDelay` is 0 or 1. |
| `reward` | Only keys the game understands: `stock`, `flags`, `survey`, `rep`, `unlock`, `key`, `vehicleEarly`. Unknown keys fail the schema check. |
| `map` | Icon, when to show, and whether it auto-tracks. |
| `repeat` | `null` for story and unique sides. For repeat jobs: `{ "pool": "haul_supply", "cooldownDays": 1, "bonusFamily": true }`. |

### World event and daily records

World events and dailies use the same record with a smaller shape.

```json
{
  "schema": 1,
  "id": "world_raider_toll",
  "kind": "world",
  "family": "threat_trail",
  "title": "Raider toll",
  "giver": { "name": "Raiders", "faction": "raiders" },
  "place": { "poi": "strip", "x": 2180, "y": -2650, "radius": 40 },
  "gate": { "dayMin": 8, "vehicle": null },
  "start": { "how": "event_ring" },
  "steps": [
    { "id": "reach", "type": "reach", "target": "strip", "radius": 40,
      "text": "Reach the toll point before it closes" }
  ],
  "twist": { "at": "reach", "type": "stock_toll", "value": { "metal": 2 },
    "text": "Pay 2 Metal or turn back." },
  "fail": [{ "type": "event_timeout" }, { "type": "leave_ring", "seconds": 30 }],
  "retry": { "mode": "none" },
  "reward": { "flags": ["toll_paid_today"] },
  "map": { "icon": "ring", "show": "event", "tracked": false },
  "repeat": { "pool": "world_toll", "cooldownDays": 3, "bonusFamily": false }
}
```

### Save shape

Add one `quests` block to the versioned survival save. It holds state, not
definitions.

```json
"quests": {
  "tracked": "story_first_light",
  "accepted": [
    { "id": "story_first_light", "step": 0, "day": 1, "deadlineDay": 1 }
  ],
  "done": ["side_picture_strip"],
  "daily": { "id": "daily_store_sweep", "day": 3 },
  "event": { "id": "world_raider_toll", "day": 8 },
  "familyBonus": { "family": "haul_sight", "day": 3 },
  "repeatPaid": { "haul_sight": 3 },
  "lastRoute": "long_mile_north"
}
```

- The save stores ids, step index and day only. Text, rewards, gates and
  twists are read from `data/game/missions.json`.
- A save with no `quests` block starts clean. A missing mission id is dropped,
  not a hard error. The HUD says: "A job is gone from this version."
- `repeatPaid` keeps the per-family daily cap. `lastRoute` stops the same
  route twice in a row.
- One autosave point on accept, step change, fail, finish and abandon.

## 11. Build order and dependencies

This is a plan. No mission code is in this PR.

1. **Phone map and pins.** One page, four card types, one tracked pin.
2. **Mission engine.** Read `missions.json`, accept, step check, fail, retry,
   save the `quests` block.
3. **Story 1 to 3.** Use only search, reach and survey steps. These exist or
   are planned in the loot and photo specs.
4. **Haul & Sight repeats.** Supply runs and photo surveys. They need only
   stock, caches and photo stations.
5. **Base defense and raid tracks.** Depends on the simple raid and the heat
   value. No raider actors.
6. **Rescue family.** Depends on survivors. Until then, the family shows as a
   locked card: "Needs a safehouse".
7. **Vault, North Gate and Signal Fire.** Depends on keys, the car, the pickup
   and the Beacon.

Out of scope for version 1: dialogue trees, cutscenes, branching mid-mission
choices, a mission shop, timed seasons, leaderboards and co-op.

## 12. Review

- **Goal:** Fix how GTA-style main and side missions live inside the survival
  sandbox without taking away freedom.
- **Plan:** Read the six named design docs, the POI list, the photo stations
  and the base sites. Write one design doc. Branch `docs/missions-design`.
  Push. Open a docs PR to `feat/rogersville-skate-world`. Do not touch game
  code. Do not merge.
- **Evidence:** This doc is based on the docs and data listed at the top. I did
  not run the game. I did not edit `web/` or `data/`. This is design text, not
  a playtest.
- **Status: ISSUES** (open question below). Every requested section is in
  this doc. The open question needs an owner decision before code work starts.

## 13. Open question

**Does a story mission pause the day clock at checkpoints, or does it run on
the live survival clock?**

- Option A: Live clock. Dusk is the deadline. This fits the survival loop and
  keeps one clock. The cost is that a slow player can fail a story mission by
  nightfall.
- Option B: Pause the clock in story steps only. This fits GTA pacing. The
  cost is that story steps become a safe window and a hiding place from night.
- Recommendation: **Option A** for side, daily and world jobs. For story
  checkpoints only, give a short grace: a failed story step restarts the next
  dawn with no stock loss. The owner picks.
