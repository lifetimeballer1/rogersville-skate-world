# F15 evidence — progression, pacing and content fill (390×844 phone rig)

Branch `f15-pacing` (off F14 `9fcfd5ef`), working tree. Probe copy of `index.html`
(coarse pointer), fresh profile (`localStorage.clear`), real mouse taps for card
buttons and Pause/Resume. Hooks only set pre-state: `setSurvivalDay`,
`setDayProgress`, `setPlayerPos`, `raidEvent` + `atDawn`, `claimLot`.

This run was split by a cloud runner restart. The ten-day table check, the
day-journal shots, the landmark shot and the day-2 weapon card were captured
before the restart; waking card, discoveries, journal FOUND section, audit and
the day-8 weapon card after it. Everything below is from the live page.

## Unlock table, day by day (live vs `docs/design/F15_UNLOCK_TABLE.md`)

`ten_day_run.json`: 10 rows, **mismatches: []**. For each day,
`__rsw.setSurvivalDay(day)` then `__rsw.f15().unlock` compared with the doc row;
`tenDays.filter(open).length === day` held every day (10/10).

| Day | Piece/recipe | Weapon at site | Side job | Night |
|---|---|---|---|---|
| 1 | piece barricade | skateboard at spawn1295 | S_OWH | hallow / hallow-bump |
| 2 | piece fence | crowbar at barn1205 | S_CHALK_2 | hallow / none |
| 3 | recipe bandage | knife at house1205 | S_CHALK_3 | hallow / door-silhouette |
| 4 | piece workbench | wrench at barn1205 | S_CHALK_1 | raider / none |
| 5 | recipe field_repair | hatchet at barn1205 | S_SCRAP | raider / none |
| 6 | recipe harden | hammer-claw at yard1205 | S_CHALK_3 | raider / none |
| 7 | piece water_collector | bat at strip | S_CHALK_1 | raider / none |
| 8 | recipe temper_barrier | crowbar at stripW | S_COURIER | raider / none |
| 9 | recipe brace_repair | hatchet at strip | S_CHALK_3 | raider / none |
| 10 | piece beacon | bat at barn1205 | S_CHALK_1 | raider / none |

Journal `TEN DAYS — ONE NEW THING A DAY`: section present, 996 px tall, each
day marked OPEN or LATER with the label built from the same rows
(`f15_journal_ten_days.png`, `f15_day02_journal.png` … `f15_day10_journal.png`).
Live weapon spawn: day 8 `TAKE THE CROWBAR` card at the strip west site
(374×233, scroll 231=231, buttons 50 px, `cardOpen:true`, `layoutAudit` ok:true,
overlaps []); real tap → `weapons: ["w-d8"]`, `w-d8.taken: true`
(`f15_day08_weapon_card.png`; day 2 barn crowbar: `f15_day02_weapon_card.png`,
`f15_day02_weapon_taken.png` from the first half).

## Waking summary (three lines)

The lines are appended to the DAWN REPORT intro card by the real rollover
(`setDayProgress(0.9995)` + `stepGame` after a real raid report was saved by
`raidEvent('hallow', 3)` → `atDawn()`):

- Day 6 card seen on screen (`f15_wake_day06.png`, 390×844, 8 s card):
  `DAY 6 · DAWN REPORT / Held: the raiders left at dawn. / Broke: nothing. /
  Cost: nothing stolen. / Banked: 14 wood · 2 metal · 8 cloth · 1 junk. /
  Last night: the raiders left at dawn. / Today: Raiders are leaving. /
  Dark in 11 min.`
- Day 7 (read after rollover): `Last night: the night passed quietly. /
  Today: Raiders are leaving. / Dark in 11 min.` — plate `#sh-goal` read
  `Raiders are leaving.`
- Day 8: `Last night: the night passed quietly. / Today: Ride to the clearing at
  the wooded outskirts. / Dark in 11 min.` — plate read `Go and find the voice /
  Ride to the clearing at the wooded outskirts — 399 m`. So the waking lines sit
  with the plate and never replace it.
- Day 2 without a report: `Last night: the night passed quietly. / Today: Ride to
  the wooded outskirts west of town. / Dark in 10 min.`

Only one waking card PNG was caught: the card lasts 8 s and each cloud probe call
takes seconds. The other days were read from `__rsw.waking()` right after the
rollover.

## Discoveries (real Use, real tap on `Take it`)

Each card: `#npc-dialogue.open.late-card`, width 374, `scrollHeight ==
clientHeight`, buttons 50 px, top y 56. Second `pressUse()` at the same spot
gives no F15 prompt (`f15Use()` null).

| Discovery | Card | Fit | Reward | Inventory before → after | Shot |
|---|---|---|---|---|---|
| The Folded Note (56,-653) | 374×258 | 256=256 | +1 chit | chits 3 → 4 | `f15_disc_note_card.png` |
| The Turnaround Cache (108,-672) | 374×283 | 281=281 | +2 wood, +1 cloth | wood 14→16, cloth 8→9 | `f15_disc_cache_card.png` |
| The Quiet Yard (196,-660) | 374×258 | 256=256 | +1 food, +1 water | food 0→1, water 0→1 | `f15_disc_yard_card.png` |
| The Strip Overlook (2150,-2640) | 374×283 | 281=281 | +2 chits | chits 4 → 6 | `f15_disc_view_card.png` |

After the four taps `__rsw.f15().state.found` = `["note","cache","yard","view"]`.
Journal `FOUND ALONG THE WAY` lists all four (`f15_journal_found.png`), and the
TEN DAYS footer reads `Landmark on the walk: The Leaning Oak, between 1295 and
1205 on Turner Lindsey.`

## Boss's call from F12 — risk-2 cache and landmark: **PASS after the fix pass**

- **Landmark: PASS.** `__rsw.f15().landmark` = `{id:'oak', name:'The Leaning
  Oak', x:84, y:-661}`; the prop is on the walk (dark leaning tree in
  `f15_landmark_leaning_oak.png`) and the name is in the journal footer and the
  guide home hint.
- **Cache: was FAIL live, FIXED and re-checked live** (details in
  `fix_pass_f15.md`). First run: the place was declared `kind: 'house'`, so the
  indoor relocation pass (`web/loot_interiors.js` `relocateLootIndoors`) moved
  it into building 370 as an interior cupboard `Check Cupboard`, at
  (110.33, −675.48), `access:'interior'`, plus a child `f15-route-cache:c1`.
  Root fix: `relocateLootIndoors` now skips any place with `fixed: true`, and
  the route cache is a ground container (`kind: 'container'`, duffel, risk 2
  forced by the fixed-place entry).
- **Live after the fix** (390×844, fresh profile, day 1): `lootDirector().listPlaces()`
  has `f15-route-cache` at **(88, −657), `access: 'ground'`, `risk: 2`,
  `noiseRadius: 15`, `label: 'Leaning Oak cache'`, `visualKind: 'duffel'`,
  `fixed: true`**, no `buildingIndex`, no `container`, no `:c1` child. Other
  house/shed places still relocate indoors (`shed:f35722da` at 108.72, −675.48).
- **Scavenge prompt at (88,−657)** (player stood there, real prompt text):
  `Search the Leaning Oak cache · LOUD 15 m · find metal, wood, cloth`
  (`#rsw-use` orb at 328,658 48×48; shot `f15_fix_route_cache_prompt.png`).
- **Taken** (Use tap → `survival.loot.tap()` via `__rsw.pressUse()`, the
  handler behind the `#rsw-use` orb; a raw mouse click in the cloud rig did not
  reach the iframe orb): toast `Found 1 parts, 2 fuel · Rare` (haul reward),
  `nearby()` null and the prompt back to `Use` after the search (0.4 s)
  (`f15_fix_route_cache_taken.png`).
- Historical finding shots (before the fix): `f15_route_cache_at_road_no_prompt.png`,
  `f15_route_cache_live_relocated.png`.

## Layout audit

- Journal sheet open (`#rsw-journal.sh-on`, body scroll region 390×726): sections
  NOW / LAST BEATS / WHAT CAME BACK / FOUND ALONG THE WAY / TEN DAYS (996 px) /
  WHAT I CHOSE. `__rsw.layoutAudit()` → `{ok:true, overlaps:[], checked:1}` with
  the controls under the sheet listed as occluded.
- Discovery card open: `cardOpen:true` (F13 modal rule), card rect 8,56 374×…
  buttons 50 px, no scroll; weapon card audit `{ok:true, overlaps:[], checked:2}`.
- One probe stumble worth noting: a stray click had opened the Pause overlay,
  which blocked `pressUse()` until Resume was tapped — not a game bug.

## Difficulty (scripted day-step sim, `difficulty.json`, not the browser)

`node web/f15_sim.js` via the F15 test; yard presets fresh = barricade T1 +
campfire, fence = T1 + 4-fence ring T1, prepared = barricade T3 + 4-fence ring T2.
Raider hit damage 12 from night 4, 24 on the finale; wake window 8 s.

| Night | Kind | Yard | Blade | HP lost | Ammo spent | Survived | Reason | Piece loss |
|---|---|---|---|---|---|---|---|---|
| 1 | hallow | fresh | skateboard | 0 | 0 | yes | held | 6 |
| 2 | hallow | fresh | crowbar | 0 | 0 | yes | slain | 16 |
| 3 | hallow | fresh | crowbar | 0 | 0 | yes | slain | 16 |
| 4 | raider | fence | crowbar | 0 | 0 | yes | slain | 48 |
| 5 | raider | fence | hatchet | 0 | 0 | yes | slain | 48 |
| 6 | raider | fence | hatchet | 9 | 0 | yes | slain | 96 |
| 7 | raider | fence | hatchet | 9 | 0 | yes | slain | 96 |
| 8 | raider | prepared | hatchet | 45 | 0 | yes | slain | 144 |
| 9 | raider | prepared | hatchet | 45 | 0 | yes | slain | 144 |
| 10 | raider | prepared | hatchet | 90 | 0 | yes | slain | 384 |

Verdicts all true: fresh holds 1–3; fence + plan holds 4–7; prepared yard holds
8–10; fresh fails 4–7; fence ring with no plan fails 4–7; T1 fence ring fails
the night-10 finale; fresh fails 8–10. Ammo spent is 0 every night (blade only).

## Not done / TEST-ONLY

- Risk-2 cache on the road: fixed and re-checked live (above, `fix_pass_f15.md`). The new `f15_fix_leaning_oak.png` was taken at (86,−650) beside the oak but the framing was not re-judged without an image viewer; `f15_landmark_leaning_oak.png` stays the verified prop shot.
- Difficulty numbers: from the node sim, not a played night in the browser.
- Waking card PNG: one day (day 6) caught; other days read via `waking()`.
- 360×780 not checked this pass.
- Audio, haptics, heights other than 390×844: not part of F15.
