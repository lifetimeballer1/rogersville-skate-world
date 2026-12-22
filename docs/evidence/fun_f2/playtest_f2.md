# Playtest record — F2 mission framework

- Date: 2026-12-22
- Tester: Buffy (Freebuff cloud browser)
- Branch: `f2-mission-framework` off `f1-first-ten-minutes` (head `4a81d720`); PR base `f1-first-ten-minutes` (retargets to `feat/rogersville-skate-world` when F1 merges)
- Device / viewport: 390×844 iframe wrapper (`/_f2_probe/wrap.html`, cache-busted copy of `index.html` with symlinks, deleted after the run), wrapper zoom 0.76 so the whole 844 px frame fits the 659 px cloud-browser window; iframe layout stays 390×844 CSS px
- Pointer: mouse. Buttons were tapped at their real screen position; the cloud browser ran at about 0.3–1 fps
- Start state: fresh profile (`localStorage` cleared) for both runs
- Hooks used (all existing probes): `__rsw.setPlayerPos`, `__rsw.setSurvivalDay`, `__rsw.survival.cycle`, `__rsw.earlyStoryAction`, `__rsw.tryHunterMelee`, `__rsw.commitCrime`, `__rsw.stepGame`, `__rsw.debugSlice.teleport`, `__rsw.debugSlice.cast`, one `__rsw.debugSlice.setStory` rewind (E3 plate). Read-only probes: `__rsw.missionHud`, `__rsw.missions`, `__rsw.journalModel`, `__rsw.journalOpen`, `__rsw.pendingMissionCard`, `__rsw.storyState`, `__rsw.profile`, `__rsw.reputation`

State dump: `playtest_state.json`. Screenshot index: `README.md`.

## What the plan asks F2 to prove

> Every story beat shows an ask, a completion card with a reward, and a clear next, and the player can open a journal on the phone and see where they are in the story and what they chose.

| Guarantee | Expected | Observed | Pass? | Shot |
|---|---|---|---|---|
| One data shape | `data/game/missions.json` holds E1–E8, M1–M6, L1–L6 with `{id, beat, ask, signal, steps[], failForward[], reward{material, capability, story}, next}` | 20 missions, shape test in `missions_test.mjs`; mid/late plate + reward checked by module tests, not by a browser walk | yes (tests) | — |
| One plate writer | story owns the plate: ask + exactly one next step + true distance; guide stays a hint chip with no distance | E2 at (0,-600): plate `Find the voice on the radio / Ride to the wooded outskirts west of town — 566 m` (566 = round(hypot(420, 380))); body class `guide-hint`, guide chip `Hint: Step on the board ahead`, no distance | yes | `s06_e2_plate.png`, `s04_e1_radio_card.png` |
| E1 keeps F1 flow | arrival and letter cards, then the broken radio call, then E1 completes; E1 plate stays off (guide owns it) | radio card `BAG RADIO · STATIC …help…` while E1 is pending; after `Got it` the E1 card opens; journal NOW shows E1 ask | yes | `s01`, `s02`, `s03`, `s04`, `s05` |
| Completion card | title, one line, reward row with icons + counts, capability, next ask, Later + Continue | e.g. E5: `E5 · COMPLETE / One week / More hunters are coming. Rogersville has seven days to prepare. / 2 chits · 2 food / UNLOCKED One week’s warning — the week counter / NEXT · E6 Give Ruth’s letter to Nathan / Later / Continue` | yes | `s05`, `s08`, `s11`, `s14`, `s14b`, `s18`, `ff04`, `ff06`, `s19` |
| Card fits 844, action pinned | panel inside 844, Continue visible, body scrolls | E1 card: panel y 257..587, body 169/169, Continue y 517..569, focus `sh-mission-continue`; E3 card with extra reward chip: panel 234..610, Continue 540..592, body 215/215 | yes | `s05_e1_card.png`, `s11_e3_card.png` |
| Reward in one call | chits, items, recipes and trust granted together, on the card, saved, back after reload | E2 card: 1 chits · 2 cloth · 1 junk + `field_repair`; wallet chits 2→3, cloth 6→8, junk 0→1, `economy.learned` `['field_repair']`; E5: `trust.hunter` −1 in the reward log; after reload (see below) | yes | `s08_e2_card.png`, `s18_e5_card.png` |
| Saved + read back after reload | wallet, learned, trust, `missionsDone`, `ledger`, `rewardLog` survive a reload | reload at stage `home`: wallet `chits 15, wood 20, metal 6, cloth 11, parts 1, food 1, water 1, junk 1` (same as `localStorage` `rsw.survival.v2`), learned `field_repair, harden, bandage, brace_repair`, trust `nathan 1, della 1, council 1, hunter 0`, `missionsDone` E1,E2,E3,E4,E6,E7 (day 1/2), 4 ledger lines, 6 reward-log rows | yes | `s19_reload_journal_top.png`, `s20_reload_journal_ledger.png` |
| Fail-forward text names the thing | contact dead/hostile/missing swaps the step for a note; ask/signal never name a person | Nathan dead: plate `Read the transmitter repair notes in the cabinet — 2888 m`, signal `Transmitter cabinet · repair notes`; Della dead: `Read the chalkboard job at the Last Stop — 73 m`, signal `Chalkboard at the Last Stop`; council dead: `Defend Rogersville` plate, then E7 card `The notice stays up`; ledger `The council was gone. I read the council notice on the Town Hall board.` | yes | `ff01`, `ff02`, `ff03`, `ff04`, `ff05`, `ff06` |
| Journal on the phone | opens from Pause or Map; NOW, last 3 beats, choice ledger in the player's words; body scrolls, close pinned, targets ≥ 44 px, safe areas | opened from Pause → `Journal` with a real tap: NOW / LAST BEATS / WHAT I CHOSE; 3 beats max; close box `[32,779,358,831]` (52 px tall, inside 844); after reload body 907/726 scrolls with close pinned; Map header gets `#rm-journal-btn` (48 px, source-checked) | yes | `s03`, `s07`, `s10`, `s13`, `s17`, `s18_e5_journal_choice`, `s19`, `s20` |

## Run A — fresh profile, hunter-dead path (E1–E4, week)

| # | Action | Observed | Shot |
|---|---|---|---|
| 1 | Title → `Begin · Survival` | arrival card, guide owns the plate (E1 plate off) | `s01_e1_arrival.png` |
| 2 | Tap `Read Ruth’s letter` | letter card; E1 journal NOW = `Read Ruth’s letter / Skate to the white house at 1205 — 139 m` | `s02_e1_letter.png`, `s03_e1_journal.png` |
| 3 | Clock hook to dusk (cycle 480/600) | radio card (`…help…`) opens; E1 pending, not shown yet | `s04_e1_radio_card.png` |
| 4 | Tap `Got it` | E1 card: 2 chits, 4 wood, unlock 1205 lot and stash, NEXT E2; wallet chits 2, wood 14 | `s05_e1_card.png` |
| 5 | Tap `Continue`, clock to morning | E2 plate 527 m from spawn; guide `guide-hint` | `s06_e2_plate.png`, `s07_e2_journal.png` |
| 6 | Ride out to the clearing (hook) | E2 card: 1 chits, 2 cloth, 1 junk, recipe `field_repair`; Continue → E3 completes on the next tick (clearing) → E3 card | `s08_e2_card.png`, `s11_e3_card.png` |
| 7 | Tap `Continue` | E4 plate `Set your own trap at the bait radio / Use the bait radio to set your snare — 0 m`; journal: last 3 beats E3, E2, E1 | `s12_e4_plate.png`, `s13_e4_journal.png` |
| 8 | `set-trap` → hunter-coming; `tryHunterMelee` at the hunter → hunter-dead; `read-fallback` at the trap; day 2 morning at 1205 → week | ledger: slate + note lines; E4 card `The trap took a life / A torn Shepherd slate says it anyway: more are coming, one week.` 3 chits, 2 metal, 1 cloth, recipe `harden` | `s14_e4_card.png` |

## Fail-forward run (same profile, five contacts dead)

| # | Action | Observed | Shot |
|---|---|---|---|
| 1 | `commitCrime({kind:'kill'})` for Nathan, Della, May Doss, Curtis Hale, Leon Ward | `deadContacts` = all five, `wanted 5`; E6 plate at `week`: `Read the transmitter repair notes in the cabinet — 2888 m`, signal `Transmitter cabinet · repair notes` | `ff01_e6_plate_nathan_gone.png`, `ff02_e6_journal_nathan_gone.png` |
| 2 | `read-transmitter` at the tower (no dialogue, Nathan dead) → `nathan` | plate: `Read the chalkboard job at the Last Stop — 73 m`, signal `Chalkboard at the Last Stop` | `ff03_e6_plate_della_gone.png` |
| 3 | `read-chalkboard` at the Last Stop (Della dead) → `della` | E6 card `The tower still stands / The cabinet notes name the next job: panel first, mast next.` 3 chits, 2 cloth, 1 parts, trust nathan +1; ledger `Della was gone. I read the chalkboard job at the Last Stop.` | `ff04_e6_card_transmitter.png` |
| 4 | `della` → `defend` on the next tick | E7 plate `Defend Rogersville / Swing at the Hallows in the square — 31 m` | `ff05_e7_plate_council_gone.png` |
| 5 | Four `swing-hallow` hits at the Hallow positions from `__rsw.debugSlice.cast()` → `council`; `talk-council` with every council member dead → `read-council-notice` → `power-out`; `repair-power` → `power` → `home` | E7 card `The notice stays up / The council is gone, the street is clear, and the lights come back on.` 4 chits, 6 wood, 2 metal, recipe `brace_repair`, trust council +1, della +1; ledger `The council was gone. I read the council notice on the Town Hall board.` | `ff06_e7_card_council_gone.png` |

The fail-forward ledger for a gone contact is recorded on completion: when the beat finished with a dead, hostile or missing contact on its route, `missionOnTransition()` in `web/game.js` writes the last matching `failForward[].ledger` line into the story state (the hunter-dead slate and note are added by their own events).

## Reload — state after the fail-forward profile

`location.reload()` → title → tap load screen → `Begin · Survival` → stage `home` (E8 active, plate `Make 1205 your home — Make 1205 Turner Lindsey home — own grid — 139 m`). Pause → `Journal`:

- NOW: E8 ask + step; LAST BEATS: The street and the lights (E7), The transmitter (E6), The trap (E4) — 3, as capped.
- WHAT I CHOSE: 4 ledger lines, newest first.
- Wallet `chits 15 / wood 20 / metal 6 / cloth 11 / parts 1 / food 1 / water 1 / junk 1`, learned 4 recipes, trust `nathan 1, della 1, council 1, hunter 0`, `missionsDone` 6, `rewardLog` 6 — all identical to the `rsw.survival.v2` JSON in `localStorage` (see `playtest_state.json` → `after_reload`).
- Body 907 px in a 726 px box (`overflow-y: auto`), close pinned at `[32,779,358,831]`.

Shots: `s19_reload_journal_top.png`, `s20_reload_journal_ledger.png`.

## Run B — fresh profile, caught path (E1–E5)

| # | Action | Observed | Shot |
|---|---|---|---|
| 1 | `localStorage` cleared, reload, title → Begin → arrival → `Read Ruth’s letter` → close | E1 journal NOW = `Read Ruth’s letter / Skate to the white house at 1205 — 139 m` | `s03_e1_journal.png` |
| 2 | Clock hook to dusk | radio card opens (real radio card, `Play call again` / `Got it`) | `s04_e1_radio_card.png` |
| 3 | `Got it` → E1 card → `Continue`; clock to morning, player at (0,-600) | E2 plate `Find the voice on the radio / Ride to the wooded outskirts west of town — 566 m`; guide `guide-hint` | `s06_e2_plate.png` |
| 4 | Ride out to the clearing → E2 card → `Continue` | stage `investigate` (E3): plate `Go and find the voice / Ride to the clearing at the wooded outskirts — 428 m`; journal NOW + last 2 beats | `s09_e3_plate.png`, `s10_e3_journal.png` |
| 5 | Ride to the clearing → tick → `trap` | E3 already in `missionsDone` (no second card, no second reward) | `s11_e3_card.png` |
| 6 | `set-trap` at the clearing → `hunter-coming`; player at (620,-830); 265 × `__rsw.stepGame(0.05)` (213 ms) | hunter walks into the snare → `caught`; teleport to town → `town` | — |
| 7 | E4 card | `E4 · COMPLETE / The trap is sprung / … / 3 chits · 2 metal · 1 cloth / NEXT · E5 Make the hunter talk` | `s14b_e4_card_caught.png` |
| 8 | `Continue` | E5 plate `Make the hunter talk / Question the hunter in town — 0 m` | `s15_e5_plate.png` |
| 9 | `question` → hunter dialogue → tap `1. “Who sent you?”` | stage `silent`; ledger `I asked the hunter: “Who sent you?”` | `s16_e5_dialogue.png`, `s17_e5_plate_silent.png`, `s18_e5_journal_choice.png` |
| 10 | `beat` → hunter-beat dialogue → tap `1. Beat him up — make him talk` | stage `week`; ledger adds `I beat the hunter until he talked.`; E5 card `One week / … / 2 chits · 2 food / NEXT · E6 Give Ruth’s letter to Nathan`; reward log E5 `{chits 2, items {food 2}, trust {hunter -1}}`; missionsDone E1–E5 | `s18_e5_card.png` |
| 11 | `Continue` | E6 plate `Give Ruth’s letter to Nathan / Ride to the transmitter tower at the edge of town — 42 m`; journal: NOW E6, last 3 E5, E4, E3 | `s19_e6_plate.png`, `s20_e6_journal_e1_e5_done.png` |

## Known issues / not proven here

- The guide hint chip (`Hint: Step on the board ahead`) sits over the right end of the non-modal radio card objective line in `s04_e1_radio_card.png`. That is the F1 layout (radio card + hint chip), unchanged by F2; the radio card body is not clipped.
- Run B step 4–5: E3's plate and journal needed a stage rewind (`__rsw.debugSlice.setStory({early:'investigate'})`) because the stage moves `investigate → trap` on the first tick after `Continue` when the player is already at the clearing. E3 was already complete, so the rewind created no card and no reward.
- Mid (M1–M6) and late (L1–L6) beats are proven by data + `missionHud()`/`completeMission()` tests in `tests/js/missions_test.mjs`, not by a browser walk.
- A real iPhone (touch HUD, safe areas, frame rate) was not re-tested in F2.
- The cloud browser ran at ~0.3–1 fps: sim time came from `__rsw.stepGame`, not from wall-clock waiting.

## Verdict

PASS on the F2 goal in the cloud browser at 390×844: every beat walked from E1 to E5 shows one ask, one step and a true distance on the plate; a completion card with title, line, reward icons + counts, capability and next ask; rewards land in `wallet`, `economy.learned` and the trust fields; the choice ledger and the last three beats survive a reload; fail-forward steps name the thing in the world, not the person.
