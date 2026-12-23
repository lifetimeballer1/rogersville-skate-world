# F10 — choices, consequences and side missions: phone-rig evidence (390×844)

Coarse-pointer probe (`_f10_probe/`, deleted), fresh profile, cloud browser.
Hooks only set save state; every beat, card and side job below was played
through the real Use button (`#use-btn`, pointer hold) or the real Use path
(`__rsw.pressUse()` → `applyMidLateUse`) and real card button taps. No
`anywhere:true` anywhere. Probe script: `_hooks.md`.

## 1. Divergence at M1 (same save, 1205 door at 154.8,-683)

State dump: `divergence_m1.json`.

| | Arm A: hide + trust | Arm B: handed over |
|---|---|---|
| Card | `Sam — 1205 doorstep` (`hide`, `turn-in`, `send-away`) | same card |
| Tapped | `1. Hide Sam inside 1205` | `2. Hand Sam to the Shepherds` |
| Ledger after | `hide-sam` → then `talk-sam` | `turn-in-sam` |
| Sam's last line | `Sam: “Samuel Thadberry.” He said his own name.` (source `name`) | `Sam goes with the Shepherds. He does not look at Eli.` (source `handed-over`) |
| Council tone | — | `neutral` |
| `mid` | `mid-done` | (next stage) |
| After page reload | ledger `hide-sam`, `talk-sam`; samLine `name` | ledger `turn-in-sam`; samLine `handed-over` |

Payoffs recorded in the ledger: `hide-sam` → `sam-line`, `side-job`;
`turn-in-sam` → `sam-line`, `council-tone`.

Shots: `f10_m1a_door_card.png`, `f10_m1a_sam_journal.png`, `f10_m1b_sam_journal.png`.

## 2. Divergence at L3 (same mid-done save, Pike at 2190,-2666)

State dump: `divergence_l3.json`.

| | Arm P: play along → take a cut | Arm C: contradict → confront |
|---|---|---|
| Pike card | `VERNON PIKE · ROADSIDE STOP` | same card |
| Tapped | `2. Play along: “You let me go.”` → `keep-silent` → `cut` | `1. Contradict him: “You never let me go.”` → `keep-silent` → `confront` |
| Ledger | `pike-play-along`, `keep-silent`, `take-cut` | `pike-contradict`, `keep-silent`, `confront-pike` |
| Pike posters | `paid` — posters + crew of 2; `Pike paid — posters and a crew of two` | `exposed` — posters with EXPOSED, crew 0; `Pike exposed — posters with no crew` |
| World | crewVisible 2, exposed 0, postersVisible 2 | crewVisible 0, exposed 2, postersVisible 2 |
| Council tone | cold; noticeColour `#b5502a` | warm; noticeColour `#7a8b6b` |
| Checkpoint | toll; roadblock `#b5502a`, passToken false | toll; roadblock `#b5502a` |
| Ending | `late-done`, mainDone true | `late-done`, mainDone true |
| After reload | ledger, posters `paid`, crew 2, world same, mainDone true | ledger, posters `exposed`, crew 0, world same, mainDone true |

Shots: `f10_l3_c_pike_card.png`, `f10_l3_c_pike_exposed.png`,
`f10_l3_p_pike_crew.png`, `f10_l3_c_council_notice.png`, `f10_l3_c_resolve_card.png`.

## 3. Consequence hooks readable on the phone

**Checkpoint pass / lock** — `REDROCK TOLL CHECKPOINT` card (370×406, bottom 572,
scroll 404 = 404, buttons 50 / wrapped 68) with 0 chits:
`1. Pay the toll (6 chits)` / `2. Run the roadblock on the skate` /
`3. Ally with the Tollmen` / `4. Go criminal — fight the Tollmen` / `Walk away`.

- Tap `4. Go criminal`: ledger `criminal-path`; `checkpoint = { mode: 'locked', label: 'Checkpoint locked — the Tollmen hold Redrock against Eli', line: 'The Redrock gap is shut. The Tollmen hold the boards across the road.', colour: '#7a1f1a' }`; `wantedHeat = { level: 5, came: 'criminal-path', label: 'Wanted heat: hunters ride the roads', hot: true }`; world `roadblockColour '#7a1f1a'`, `noticeColour '#7a1f1a'`; journal row `checkpoint: Checkpoint locked — The Tollmen hold Redrock against Eli`,
  `wanted-heat: Wanted heat: hunters ride the roads`,
  `side-job: Deliver a note: LOCKED — the Tollmen watch the road`.
  The world shot shows the player on the red-locked roadblock seal at Redrock and
  the council notice radio (`TOWN HALL BOARD · COUNCIL NOTICE`).
  Shots: `f10_l2_checkpoint_card.png`, `f10_l2_criminal_lock.png`.
- Pass arm (`pay` with 4+ chits → `checkpoint.mode 'pass'`, roadblock `#7a8b6b`,
  `passToken true`) is covered by the headless test; not re-shot in this run
  (`f10_l2_pay_pass.png` was not captured — the pass token state was seen in the
  courier run where the checkpoint card offered `Show the pass and ride through
  Redrock`).

**Side-job lock / open** — shots from the first part of this run:
`f10_side_note_locked.png` (ledger `run-roadblock`: board prompt `locked tonight`,
`Deliver a note: LOCKED — the Tollmen watch the road`) and
`f10_side_note_open.png` (ledger `pay-toll`: `Relay courier run: OPEN — Eli has
a way past Redrock`).

**Sam's last line, council tone, wanted heat, journal** — shots
`f10_journal_what_came_back.png`, `f10_journal_what_i_chose.png`,
`f10_m1a_sam_journal.png`, `f10_m1b_sam_journal.png`, `f10_ledger_card.png`.
Journal sections in order: NOW, LAST BEATS, WHAT CAME BACK, SIDE JOB, SAM,
WHAT I CHOSE. No trust or heat number appears in the HUD asks.

## 4. Side missions (real Use + card taps)

| Job | Card | Size / fit | Buttons | Result |
|---|---|---|---|---|
| Board (day 1) | `LAST STOP · CHALKBOARD` | 370×375 at (10,160), bottom 535, scroll 373 = 373 | 50 / 68 / 50 | chalk = `Clear a cache` (`S_CHALK_1`) |
| On the Way Home | `ON THE WAY HOME` | 370×407, bottom 567, scroll 405 = 405 | 68 / 50 / 50 / 50 | `move-patrol` → `S_OWH · COMPLETE` |
| OWH completion | `#sh-mission.sh-on` | full 390×844 | Later 52, Continue 52 | `The patrol turns back`, 3 chits · 1 cloth · 1 food, UNLOCKED `The escort road is checked` |
| Scrap run (take) | `WORKBENCH · 1205` | 370×248, bottom 408, scroll 246 = 246 | 50 / 50 | `take-scrap` → `S_SCRAP` step 1 |
| Scrap run (hand in) | `WORKBENCH · SCRAP RUN` | 370×280, bottom 440, scroll 278 = 278 | 50 / 50 / 50 | `hand-in` → `S_SCRAP · COMPLETE` |
| Scrap completion | `#sh-mission.sh-on` | full 390×844 | 52 / 52 | `The workbench has stock`, 2 chits · 1 metal, UNLOCKED |
| Courier (take) | `RELAY · FIRST LIGHT EDGE` | 370×248, bottom 408, scroll 246 = 246 | 50 / 50 | `take-courier` → `S_COURIER` step 1 |
| Courier (packet) | `RELAY · TOLL-RUN COURIER` | 370×306, bottom 466, scroll 304 = 304 | 50 / 50 / 50 | `take-packet` → step 2 |
| Courier (checkpoint) | `RELAY · TOLL-RUN COURIER` | 370×298, bottom 458, scroll 296 = 296 | 68 / 50 / 50 | `ride-ditch` → `S_COURIER · COMPLETE` |
| Courier completion | `#sh-mission.sh-on` | full 390×844 | 52 / 52 | `The packet reaches Relay`, 3 chits · 1 parts, UNLOCKED `Relay has a pass through Redrock` |
| Chalk job | `f10_side_chalk_card.png`, `f10_side_chalk_complete.png` | (first part of run) | — | done → completion card |

Chalkboard rotation read in the same session: day 1 `S_CHALK_1` (Clear a cache),
day 2 `S_CHALK_2` (Hold a door), day 3 `S_CHALK_3` (Deliver a note).

Shots: `f10_side_board.png`, `f10_side_owh_card.png`, `f10_side_owh_complete.png`,
`f10_side_scrap_card.png`, `f10_side_scrap_turnin.png`,
`f10_side_scrap_complete.png`, `f10_side_courier_card.png`,
`f10_side_courier_packet.png`, `f10_side_courier_checkpoint.png`,
`f10_side_courier_complete.png`, `f10_side_chalk_card.png`,
`f10_side_chalk_complete.png`, `f10_side_note_locked.png`,
`f10_side_note_open.png`.

Ledger after this run: `turn-in-sam`, `job-fence`, `job-wood`, `job-water`,
`keep-drawing`, `read-note`, `s-owh`, `s-owh-move-patrol`, `s-scrap`, `s-courier`,
`s-courier-take`, `s-courier-ditch`.

## 5. Combined failure in the browser (all contacts dead, 0 chits, no letter, Sam gone, wanted 5)

- **Walker** (`__rsw.contactsWalkerAll()` in the page, 4 resolve choices):
  `ok: true`, `complete: true`, `beats { early: true, mid: true, late: true, ending: true, ledgerRead: true }`,
  `mismatches: []` for `confront`, `families`, `cut`, `leave`.
  Data: `playtest_state.json` → `combinedFailure.walkerAll`.
- **Real-tap run (fresh profile)**: day 15; `commitCrime({kind:'kill'})` on
  `npc-nathan`, `npc-della`, `npc-may-doss`, `npc-curtis-hale`, `npc-leon-ward`,
  `npc-red-hollis`, `npc-sam`, `npc-vernon-pike`; `setWanted(5)`; `chits = 0`;
  no letter (fresh save). Every beat by Use + card tap:
  `Sam — 1205 doorstep` → `2. Hand Sam to the Shepherds` (`turn-in-sam`);
  `1205 — the yard work` → `Mend the fence line alone`, `Split wood for the stove alone`,
  `Haul water to the barn alone` (`job-fence`, `job-wood`, `job-water`);
  `Sam's coat — the drawing` → `1. Keep the drawing` (`keep-drawing`);
  `1205 — the coat tag` → `1. Read the coat tag` (`read-note`), `mid-done`;
  seal observation at Highway 72 East → `checkpoints`, `sealsSeen true`;
  `REDROCK TOLL CHECKPOINT` → `4. Go criminal — fight the Tollmen` (`criminal-path`,
  checkpoint locked `#7a1f1a`, wanted heat 5, council notice radio);
  `NEW TOLL SIGNS · US-72` (Pike dead) → `1. Read the toll signs and move on` (`pike-leave`);
  Waterloo bounty poster radio; `CYPRESS VAULT · TOLLMEN LEDGER` → `1. Read the Tollmen ledger`
  → Ruth reveal radio `Ruth Bell died 3 October — before Eli arrived. … Close the ledger`
  → ledger choice card (only `1. Say nothing`, `Nathan is gone.`) → `keep-silent` (`read-ledger`);
  `THE ROAD · RESOLVE` → `1. Confront Pike` → **`MAIN STORY COMPLETE · FREE ROAM`**
  radio card (`The road is yours. … Keep riding`), `late = 'late-done'`, `mainDone = true`.
  Final ledger: `turn-in-sam`, `job-fence`, `job-wood`, `job-water`, `keep-drawing`,
  `read-note`, `criminal-path`, `pike-leave`, `read-ledger`, `keep-silent`, `confront-pike`.
  Shots: `f10_combined_ledger_card.png` (370×322, no scroll, `Say nothing` 50 px),
  `f10_combined_ending_card.png`.

## 6. Findings (browser run)

1. **Radio card fit on 390×844 (F3/F8 component):** the ending card
   `MAIN STORY COMPLETE · FREE ROAM` (306×300 at (8,150)) scrolls — its body is
   cut at `OBJECTIVE: Main story …` and the dismiss button `Keep riding` is
   **46 px**, not 50 px. The `TOWN HALL BOARD · COUNCIL NOTICE` radio card also
   scrolls (text cut) with `Got it` 46 px. Side and late choice cards are fine
   (no scroll, buttons 50 px or wrapped 68 px; completion cards 52 px).
   Also the guide hint (`Hint: Step on the board ahead`) is drawn on top of
   the radio card.
2. **Resolve target:** the resolve Use lives at `PIKE_SITE` once the ledger is
   read (`midLateTarget`: `resolve` → `ledgerFound ? PIKE_SITE : LEDGER_SITE`),
   so `_hooks.md`'s "resolve at LEDGER_MARKER" is only right before the read.
3. `stageLate` does not reset `mainDone`: re-staging a late beat on a save that
   already reached `late-done` is blocked by `midLateArcs.complete()`; pass
   `mainDone: false` in `extra` when re-staging (probe note).

## 7. Not done / not verified in browser

- `f10_l2_pay_pass.png` (checkpoint pass arm by a real `pay` tap) — covered by
  headless tests; the pass token was seen only as the courier card offering
  `Show the pass and ride through Redrock`.
- `families`, `cut`, `leave` resolve branches by real tap in this run (checked
  by the walker + F8 run; `confront` was tapped live here).
- `take-cut` was played in arm P (earlier part of the run) with real taps;
  `run`/`ally`/`criminal` as separate L2 arms (only `criminal` tapped live).
- The `f10_journal_what_came_back.png`, `f10_journal_what_i_chose.png`,
  `f10_l3_*` and `f10_side_note_*` shots come from the first part of this run
  (before the runner restart); their text was not re-read from files.
- Audio, and the 30 s waiting/carrying checks — headless only.
