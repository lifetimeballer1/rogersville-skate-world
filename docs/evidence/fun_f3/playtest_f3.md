# Playtest record — F3 early arc mission pass (E1–E8)

- Date: 2026-12-22
- Tester: Buffy (Freebuff cloud browser)
- Branch: `f3-early-arc` off `f2-mission-framework` (head `756e27d9`); PR base `f2-mission-framework` (retargets to `f1-first-ten-minutes`, then `feat/rogersville-skate-world`, as those land)
- Device / viewport: 390×844 iframe wrapper (`/_f3_probe/wrap.html`, copy of `index.html` with symlinks, deleted after the run), wrapper zoom 0.76; iframe layout stays 390×844 CSS px
- Pointer: mouse taps for the main buttons (Read, Continue, Got it); DOM click/dispatch through the same handlers where the 0.3–1 fps cloud browser lagged
- Start state: fresh profile (localStorage cleared) for Run A and again for the fail-forward run
- Hooks used (existing probes): `__rsw.setPlayerPos`, `__rsw.setSurvivalDay`, `__rsw.survival.cycle`, `__rsw.stepGame`, `__rsw.earlyStoryAction`, `__rsw.tryHunterMelee`, `__rsw.commitCrime`, `__rsw.grantResources`, `__rsw.debugSlice.cast`, `__rsw.radioLog`, `__rsw.earlyScenes`, `__rsw.missionHud`, `__rsw.weekHud`, `__rsw.openJournal`
- Skills used: `level-design` (trap/escort-road/square layout and gating), `audio-design` (radio voice, squelch, watcher hum), `pstack-agent-direction` (plan, report, evidence). What each changed is in the commit and the PR body.

State dump: `playtest_state.json`. Screenshot index: `README.md`.

## What the plan asks F3 to prove

> E1–E8 play as missions rather than cards between teleports. The voice is heard over the radio, the trap is set and waited on, the hunter is escorted, the interrogation is a real scene, the watcher watches, the street fight is defended with the town, the generator is cut and fixed, and 1205 is home.

## Run A — fresh profile, caught hunter, E1 → E8

| # | Beat | Action | Observed in the browser | Shot |
|---|---|---|---|---|
| 1 | E1 | Arrival card → Read Ruth’s letter (tap) | Letter sheet with Radio log: `…help… — the broken call · on air`, `The voice again · locked` | `s01`, `s02` |
| 2 | E1 | Clock hook to dusk → radio card → Got it → Continue | `BAG RADIO · STATIC …help…`; E1 card `1205 is yours` 2 chits + 4 wood; NEXT E2; plate at spawn `Ride to the wooded outskirts west of town — 527 m` | `s03`, `s04` |
| 3 | E2 | Day 3 near the clearing | Second call radio card `…help… Again. Two days later, same broken voice`; radioLog help2 live; E2 card `Someone is out here` 1 chits, 2 cloth, 1 junk; NEXT E3 | `s05`, `s06`, `s07` |
| 4 | E3 | Read the Shepherd sign; read the note on the bait radio | `SHEPHERDS’ SIGN / FISH THE TOWNS`; `BAIT RADIO · NOTE / BAIT RADIO — DO NOT MOVE IT`; edge Hallow at the clearing edge (visible, not turning); E3 card `The voice is bait` 2 chits, 1 food, 1 water; NEXT E4 | `s08`, `s09`, `s10` |
| 5 | E4 | `set-trap`; hunter walks in; hide spot + cone; escort; walk to town | Plate `Set your own trap at the bait radio` with hide-spot ring; `hunterCone.visible` and `hideSpot.visible` true; hunter at (453, −969); caught → E4 card `The trap is sprung` 3 chits, 2 metal, 1 cloth; NEXT E5; escort with patrol on the road (pose samples in the JSON); stage town | `s11`, `s12`, `s13`, `s14` |
| 6 | E5 | Hunter dialogue `power`; beat dialogue ×3 | `Captured hunter` with 3 questions; silent; `hunterHits` 1 → 2 → 3 with `early` staying `silent` after hits 1 and 2; third hit → `week`, deadline day + 7, week HUD `ONE WEEK TO PREPARE · 7 DAYS LEFT`; E5 card `One week` 2 chits, 2 food; NEXT E6 | `s15`, `s16`, `s17`, `s18`, `s22` |
| 7 | E6 | Watcher sighting; Nathan `mama`; Della `accepted` | Watcher card `TOWN EDGE · A HALLOW WATCHING`; `watcher.visible` true; Nathan `Nathan Bell` named replies; Della `Della Price — Last Stop`; E6 card `Nathan has the letter` 3 chits, 2 cloth, 1 parts; NEXT E7 | `s23`, `s24`, `s25`, `s27`, `s28` |
| 8 | E7 | Defend; swing ×5; council `thanks`; inspect; grant; repair | HUD chip `HALLOWS ×3 · TOWN 3/3`; council dialogue names May Doss, Curtis Hale, Leon Ward; sabotage card; `Repair generator — needs 2 parts, 1 wood` then `Repair generator — 2 parts, 1 wood`; lights on; E7 card `The street held` 4 chits, 6 wood, 2 metal; NEXT E8 | `s29`–`s35` |
| 9 | E8 | Reload at home → Build button highlight → claim → Barricade → Campfire tile + Place → `make-home` | Build button class `sh-hint-pulse` (`earlyScenes().buildHint` true); plate `Barricade the front door at 1205 — 0 m`; after barricade `Put a light in the yard — campfire or torch — 0 m`; after placing the campfire, `Make 1205 home`; E8 card `1205 is home` 5 chits, 8 wood, 3 metal; NEXT M1; journal NOW M1, LAST BEATS E8/E7/E6, 4 ledger lines | `s36`–`s39` |
| 10 | Totals | State dump | `missionsDone` E1..E8 (8), `rewardLog` rows E1..E8 (8), chits 2/1/2/3/2/3/4/5, ledger 4 lines | `playtest_state.json` |

## Fail-forward run — fresh profile, hunter killed, council missed, no cache opened

| # | Beat | Observed in the browser | Shot |
|---|---|---|---|
| 1 | E1–E3 | Same flow (letter, first call, second call, E3 card) | `ff00` |
| 2 | E4 dead | `set-trap` → `hunter-coming` → `tryHunterMelee` at the hunter → `hunter-dead`, `hunterOutcome dead`; E4 card `The trap took a life — A torn Shepherd slate says it anyway: more are coming, one week.` | `ff01` |
| 3 | E5 dead-hunter step | E5 active: `Get the hunter’s warning — Read the torn Shepherd slate and tracks at the trap — 58 m`; read slate → ledger `The hunter died. I read the torn Shepherd slate and tracks at the trap.`; next step `Read the Shepherd note at 1205 in the morning — 403 m`; next day at 1205 → week, ledger `A Shepherd note at 1205 in the morning: more are coming, one week.`; E5 card at the week banner `One week` 2 chits, 2 food. **E5 did not skip.** | `ff02`, `ff02b`, `ff03` |
| 4 | E6 contacts dead | Five `commitCrime({kind:'kill'})`; E6 plate `Read the transmitter repair notes in the cabinet — 34 m` (signal `Transmitter cabinet · repair notes`); `read-transmitter` → nathan; `Read the chalkboard job at the Last Stop — 72 m`; `read-chalkboard` → della; ledger `Della was gone. I read the chalkboard job at the Last Stop.`; E6 card `The tower still stands` 3 chits, 2 cloth, 1 parts; NEXT E7 | `ff04`, `ff05` |
| 5 | E7 council missed | Defend, hallow chip; E7 plate `Read the council notice on the Town Hall board — 10 m` (signal `Council notice on the Town Hall board`); `read-council-notice` → `councilPledge notice` → power-out + sabotage card; repair label `Repair generator — 2 parts, 1 wood` → power, lights on; at 1205: E7 card `The notice stays up — The council is gone, the street is clear, and the lights come back on.` 4 chits, 6 wood, 2 metal; NEXT E8; E8 plate `Barricade the front door at 1205 — 0 m` | `ff06`, `ff07`, `ff08` |

The clearing cache was never opened in this run: no Use or loot action on any cache was pressed; items in the wallet come from the mission cards only (F2 fail-forward carries the same note).

## Seen in the browser vs proven only by test

Seen in the browser (shots + DOM text): every beat plate and completion card E1–E8, reward rows and the 8-row reward log, the locked Day 3 radio line from Day 1, the second call card, the Shepherd sign and bait-radio note cards, the edge Hallow standing at the clearing edge, the hide-spot ring, the hunter's flashlight cone, the escort, the hunter's three dialogue questions and three-hit progression to the week banner, the watcher card and its visible rig, Nathan and Della dialogues, the hollow counter and townsfolk chip, the named council dialogue, the sabotage card, the generator repair cost label before/after resources, street lights on, the Build button highlight class, the barricade and campfire placement, the E8 card, the journal at `early-done`, and the fail-forward plates/cards/ledgers above.

Proven only by test (`tests/js/f3_early_arc_test.mjs`, `tests/js/fun_smoke_test.mjs`):
- audio: `playRadioVoice` (quiet recorded murmur under static + squelch tail) and `startWatcherHum`/`stopWatcherHum` (recorded loop, start/fade) are wired and called; the headless browser has no sound;
- `patrolSpots` cone detection and the hunter holding still while the cone is on Eli; `edgeHallowTurns` loud/quiet/swing/far rule; `watcherLeaves` dawn rule; `nathanRadioOpen` condition matrix;
- the hunter's per-hit spoken lines (`HUNTER_HIT_LINES`) returned by the dialogue handler; the E5 dead/escaped outcome story lines on the card; `repairCost` deduction (2 parts, 1 wood); the build highlight firing once (`buildHintShown`);
- the four new headless guards: every early beat has an ask and one step (21 stage variants), E5 never skips (caught, dead, escaped, with and without the 1205 note), one reward per beat, no second plate writer / reward path.

## Checks

- `node tests/js/missions_test.mjs` → `missions PASS (25 checks)`
- `node tests/js/f3_early_arc_test.mjs` → `f3 PASS (13 checks)`
- `node tests/js/fun_smoke_test.mjs` → 15 checks: **14 passed, 1 failed** (`late-use-no-choice`, the only known failure in `tests/js/fun_smoke_known_failures.json`); `--selftest` → 15 passed, `selftest OK`
- `python3 -m pytest tests -q` → **191 passed, 1 skipped**
- F2 flow kept: missions_test unchanged (25 checks), smoke F2 checks unchanged; three F2 story tests (`story_state_test.mjs`, `vertical_slice_test.mjs`, `story_slice2_test.mjs`) were updated for the F3 rule "the hunter reacts after each hit; the third hit breaks him" (they now chain three hits instead of one).

## Known issues carried, not new

- `late-use-no-choice` (F0 finding 3) is still the only known smoke failure.
- F1 guide hint chip can overlay the right end of the non-modal radio card objective line (unchanged).

## Jesce story calls

1. E5 dead/escaped card line: the dead path now ends E5 with "He died with the warning on him. A torn slate says it: more are coming, one week." (escaped: "He ran, but the slate and the note say it anyway…"). Keep, or use the plain "More hunters are coming" line for all E5 endings?
2. The Hunter-beat dialogue is now three taps (one hit per choice) so the hunter reacts after each hit. Confirm pace is right for the scene (the physical melee path was already 3 hits).
3. First-person fail-forward tone in F3 (new): "The hunter died. I read the torn Shepherd slate and tracks at the trap." / "A Shepherd note at 1205 in the morning: more are coming, one week." / "Della was gone. I read the chalkboard job at the Last Stop." / "The council was gone. I read the council notice on the Town Hall board." — flag if any sounds off-Bible.
4. E8 first-build order: barricade first, then one light (campfire or torch), then "Make 1205 home". In F1 the lot is claimed during the day-1 guide; a player who never claimed still claims from the Build panel before barricading. Confirm the claim should stay in the Build panel rather than in the E8 step text.
