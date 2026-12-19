# Day length + death cost (slice 5)

Pure rules: `web/day_cycle.js`. Wiring: `web/game.js` (import, `dayLengthFor`
alias, `startRun`/`startSurvivalMode` respawn, `finishSurvivalDeath`).
Tests: `node tests/js/day_cycle_test.mjs`.

## Day table (cycle seconds; progress fractions unchanged)

Anchors: skate ~10 m/s, bike ~12 m/s, car ~24.2 m/s; 1295→1205 ≈ 140 m
(14 s skate); base→Strip ≈ 3715 m (154 s car one way, 307 s round trip,
310 s bike one way). Daylight = dawn→dusk (0.75); night = 0.8→1.0.

| Day | Cycle | Daylight | Night | Sleep from (0.62) | Buys |
|-----|-------|----------|-------|-------------------|------|
| 1   | 360   | 270      | 72    | 223               | 1205 + ~1 km skate round trip + parts-hunt searches |
| 2   | 420   | 315      | 84    | 260               | Strip round trip leaves ~8 s loot: town not yet wise |
| 3   | 480   | 360      | 96    | 298               | First expedition: round trip + ~53 s stops before dusk |
| 4   | 540   | 405      | 108   | 335               | Round trip + ~98 s stops |
| 5+  | 600   | 450      | 120   | 372               | Round trip + ~143 s stops; 2-minute night defence |

Days never shrink (old Day 5+ was 120 s — shorter than the one-way drive).
Progress semantics are untouched for slice 3: sleep from 0.62, dusk 0.75,
night/swarm/raid 0.8, night-3 event 0.86 (29 s into night 3), dawn 1.0.
Needs: a Day 5+ cycle drains ~54 thirst / ~36 hunger, so roughly one water
and one food a day holds the line (garden/water economy, slice 4).

## Death rules (riskier, not too hard)

- **Clock kept.** Same day, same cycle position; die at night, wake at
  night. The pending respawn is persisted (`profile.flags.deathRespawnV1`,
  day-checked) so a reload on the death screen cannot reset to dawn.
- **Carried haul lost.** Backpack/haul contents are gone; stashed/trunk/
  crate goods are safe. Chits survive (pocket scrip). Today's wiring passes
  the loot haul as `carried` and keeps the old −1 wallet unit, because build
  resources auto-bank to the wallet until slice 2 lands.
- **Needs not refilled.** Health/stamina wake at 50; hunger/thirst capped
  at 50 with a floor of 25 (no starvation death loop).
- **Respawn** at the claimed base site centre, else back at 1295, on foot/
  board — the car stays parked where it stopped.
- **Raid at most once tonight.** Already resolved → untouched. Active →
  `atDeath()` once. Past nightfall unresolved → abstract resolve once.
  Not started yet → not dodged and not pre-resolved; with the clock kept it
  still comes at nightfall. A failed resolve leaves the night unsettled so
  the normal nightfall path settles it exactly once.
- **Recap teaches:** names the lost pack, says the clock kept running, and
  lands the lesson — stash the haul at home before dark.

## Merge / conflict points vs parallel slices

- **Slice 1 (car parts):** unique parts in the pack must be passed as
  `protectedKeys` to `resolveDeath` or dropped recoverably — never vanished
  (a lost unique part + emptied source could soft-lock the car). Death
  respawn forces skate/walk in `startRun`; keep that ahead of the parts
  gate's vehicle logic. Day 1 is now 360 s for the parts hunt.
- **Slice 2 (storage wiring):** THE merge point. `finishSurvivalDeath`
  currently passes `survival.loot.inventory()` as `carried`; pass the
  backpack container's contents instead, apply `keptCarried` back to the
  backpack, and drop `deathPenaltyFromWallet()` (the −1 only exists while
  build resources auto-bank). Trunk/crate contents must NOT be passed.
  Backpack no longer persists across death — that change is owned here.
- **Slice 3 (night ramp + sleep):** fractions 0.62/0.8/0.86 are exported
  from `day_cycle.js` (`SLEEP_FROM_AT`/`NIGHT_AT`/`NIGHT_EVENT_AT`) and
  unchanged; only seconds scale. Sleep must advance the same cycle this
  slice preserves on death — a death respawn record from before a sleep
  is day-checked and drops itself. `startSurvivalMode(deathRespawn)` and
  the intro branch are shared surface.
- **Slice 4 (blueprints/garden/water):** longer cycles raise daily
  food/water burn (~54 thirst/day at Day 5+); garden/water yields should
  be priced against the table above, not the old 120–300 s cycles.
- **Shared game.js hunks:** import line, day-length block (~line 205),
  probe line (`__rsw.deathRespawn`), `startRun` needs/position/vehicle,
  `startSurvivalMode` signature/cycle/HUD/intro, `finishSurvivalDeath`.
  No new preloads, no dynamic lights, no new assets.

## Known limits

- Manual restart (R / pause restart) during a run still resets to dawn —
  pre-existing restart semantics, not the death path; closing it is a
  separate call.
- Respawn point is the claimed site centre; if a future base layout puts a
  collider exactly there, collision push-out/stuck-escape has to clear it.
- `claimedBaseId()` is the existing claim authority; if it reports a site
  the player has not really claimed yet, respawn follows it.
