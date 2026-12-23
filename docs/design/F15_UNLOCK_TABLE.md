# F15 unlock table — one new thing each day of the ten

Source of truth: `web/f15_pacing.js` (`UNLOCK_TABLE`). The journal page shows
the same rows under **TEN DAYS — ONE NEW THING A DAY** (built from
`tenDaysJournal(day)`). Every key below is a real key in the game data:

- **piece** — `kind id`: a base piece (`data/game/base_pieces.json`, gated by
  its blueprint in `web/start_route.js`) or a recipe (`data/game/recipes.json`).
- **weapon at site** — a `WEAPON_DEFS` id (`web/weapons.js`, melee/tools only,
  never a gun) and a site id from `WEAPON_SITES` (scene metres, clear of
  buildings and hazard radii). The weapon is a world pickup on its day:
  stand at the site, tap Use, take it once.
- **side job** — a mission id from `data/game/missions.json` (`arc: side`).
  Day 1 is Della's On the Way Home, day 5 the workbench scrap run, day 8 the
  Relay courier run; other days are the chalkboard rotation
  (`S_CHALK_1..3`).
- **night** — `kind / event`: the enemy kind from `NIGHT_KINDS` (`web/f7_nights.js`)
  and the scripted ramp event id from `NIGHT_RAMP` (`web/night_ramp.js`), or
  `none` when the night has no scripted beat.

A thing opens at the dawn of its day: `isUnlocked(kind, id, day)` is true
from that day on. Prices and rewards are unchanged from F5/F6.

| Day | Piece (kind id) | Weapon (id at site) | Side job (mission id) | Night (kind / event) | What the player sees |
|---|---|---|---|---|---|
| 1 | piece barricade | skateboard at spawn1295 | S_OWH | hallow / hallow-bump | Barricade · Skateboard at 1295 Turner Lindsey · Della's On the Way Home · Hallow — one slow Hallow |
| 2 | piece fence | crowbar at barn1205 | S_CHALK_2 | hallow / none | Fence · Crowbar at 1205 barn · Della's chalkboard: hold the 1205 door · Hallow — a little quiet |
| 3 | recipe bandage | knife at house1205 | S_CHALK_3 | hallow / door-silhouette | Bandage · Kitchen knife at 1205 front yard · Della's chalkboard: carry the note · Hallow — something at the door |
| 4 | piece workbench | wrench at barn1205 | S_CHALK_1 | raider / none | Workbench · Adjustable wrench at 1205 barn · Della's chalkboard: clear the ridge cache · Raider — first raider |
| 5 | recipe field_repair | hatchet at barn1205 | S_SCRAP | raider / none | Field repair · Hatchet at 1205 barn · Workbench scrap run · Raider — pressure builds |
| 6 | recipe harden | hammer-claw at yard1205 | S_CHALK_3 | raider / none | Harden barrier · Claw hammer at 1205 back yard · Della's chalkboard: carry the note · Raider — pressure builds |
| 7 | piece water_collector | bat at strip | S_CHALK_1 | raider / none | Water collector · Baseball bat at US-72 strip · Della's chalkboard: clear the ridge cache · Raider — hard nights |
| 8 | recipe temper_barrier | crowbar at stripW | S_COURIER | raider / none | Temper barrier · Crowbar at US-72 strip west · Relay courier run · Raider — hard nights |
| 9 | recipe brace_repair | hatchet at strip | S_CHALK_3 | raider / none | Brace repair · Hatchet at US-72 strip · Della's chalkboard: carry the note · Raider — hard nights |
| 10 | piece beacon | bat at barn1205 | S_CHALK_1 | raider / none | Beacon · Baseball bat at 1205 barn · Della's chalkboard: clear the ridge cache · Raider — the long dark |

## Rest of the F15 content

**Waking summary (three lines, on the dawn card with the report, never on the
mission plate):** `Last night: …` (from the dawn report's first line),
`Today: …` (the live mission ask), `Dark in N min.` (`NIGHT_AT` minus the
current day progress × the day's cycle length). Pure builder:
`wakingSummary()` / `wakingCard()`.

**Discoveries along Turner Lindsey and the strip** (Use at the site → card →
reward once → journal `FOUND ALONG THE WAY` + the choice ledger):

- `note` — **The Folded Note** at (56, -653) — +1 chit, taped to the paper. — "A supply list in pencil, tucked under a fence staple on Turner Lindsey: "wood, cloth, chits — lock the door, leave a light.""
- `cache` — **The Turnaround Cache** at (108, -672) — +2 wood, +1 cloth. — "A milk crate under the white-house drive, with a note from whoever lived here last: "Traded two boards for a dry place. Worth it. Take what is left.""
- `yard` — **The Quiet Yard** at (196, -660) — +1 food, +1 water. — "A fenced yard past 1205 that nobody has broken into. A crate of water and a tin left out for the next one down the road."
- `view` — **The Strip Overlook** at (2150, -2640) — +2 chits. — "From the rise above US-72 you can see the whole strip: the checkpoint, the poles, the long road west. Two chits sit on the rail, left for whoever climbs up."

**Boss call from F12 on the spawn → 1205 walk:**

- Risk-2 cache `f15-route-cache` — the **Leaning Oak cache** (label `Leaning Oak cache`; the prompt reads "Search the Leaning Oak cache · LOUD 15 m") at (88, -657): kind `container` (ground, a duffel beside the road), risk **2** (LOUD), noise radius 15 m, 5.9 m off the road centreline, outside every hazard radius and building footprint. It is a fixed planner place (`fixed: true`) and `relocateLootIndoors` never moves a fixed place indoors, so it stays on the roadside.
- Landmark `oak` — **The Leaning Oak** at (84, -661), radius 7 m, height 7.5 m, built in `web/landmarks.js` beside the cache. Walk line: "Follow Turner Lindsey about 140 m to 1205. Pass The Leaning Oak on your right." (guide hint `home`, the cache card and the journal).
