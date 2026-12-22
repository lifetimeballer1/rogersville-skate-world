# fun_f2 — mission framework evidence

F2 evidence for `docs/design/GAME_FUN_PLAN.md` (§6 F2). The playtest record is
`playtest_f2.md`; the state dumps (before/after reload, fail-forward, run A /
run B) are `playtest_state.json`.

All screenshots are 390×844 PNG of the game iframe (`Page.captureScreenshot`,
clip 390×844), taken in the Freebuff cloud browser on a cache-busted copy of
`index.html` (`/_f2_probe/`, symlinks to the same files; removed after the run).

| File | Run | What it shows |
|---|---|---|
| `s01_e1_arrival.png` | A | Fresh profile arrival card at 0:00; guide owns the plate (E1 plate off). |
| `s02_e1_letter.png` | A | Ruth's letter card; clock held. |
| `s03_e1_journal.png` | B | Journal from Pause on E1: NOW `Read Ruth's letter` / `Skate to the white house at 1205 — 139 m`; no beats, no choices yet; pinned close. |
| `s04_e1_radio_card.png` | B | Broken radio call card (`BAG RADIO · STATIC …help…`); E1 completion card is queued behind it (F1 flow). |
| `s05_e1_card.png` | A | E1 completion card: `1205 is yours`, 2 chits, 4 wood, unlock, `NEXT · E2`; panel 257..587, Continue 517..569, focused. |
| `s06_e2_plate.png` | B | E2 plate: `Find the voice on the radio / Ride to the wooded outskirts west of town — 566 m`; guide is a hint chip with no distance. |
| `s07_e2_journal.png` | A | Journal on E2: NOW 527 m, LAST BEATS Arrival with what it paid. |
| `s08_e2_card.png` | A | E2 completion card: 1 chits, 2 cloth, 1 junk, recipe `field_repair`. |
| `s09_e3_plate.png` | B | E3 plate: `Go and find the voice / Ride to the clearing at the wooded outskirts — 428 m`. |
| `s10_e3_journal.png` | B | Journal on E3: NOW + last beats (The voice again, The broken “help”). |
| `s11_e3_card.png` | A | E3 completion card: 2 chits, 1 food, 1 water, unlock; Continue 540..592. |
| `s12_e4_plate.png` | A | E4 plate: `Set your own trap at the bait radio / Use the bait radio to set your snare — 0 m`. |
| `s13_e4_journal.png` | A | Journal on E4: LAST BEATS capped at three (E3, E2, E1) with reward lines. |
| `s14_e4_card.png` | A | E4 completion card, hunter-dead outcome: `The trap took a life`; 3 chits, 2 metal, 1 cloth, recipe `harden`. |
| `s14b_e4_card_caught.png` | B | E4 completion card, caught outcome: `The trap is sprung`; NEXT E5. |
| `s15_e5_plate.png` | B | E5 plate at town: `Make the hunter talk / Question the hunter in town — 0 m`. |
| `s16_e5_dialogue.png` | B | Hunter dialogue in town: three asks + Walk away. |
| `s17_e5_plate_silent.png` | B | E5 plate at silent: `Beat him up — make him talk — 0 m`. |
| `s18_e5_journal_choice.png` | B | Journal on E5: NOW + last beats (The trap, The voice again, The broken “help”). |
| `s18_e5_card.png` | B | E5 completion card: `One week`; 2 chits, 2 food, week counter; ledgers include `I beat the hunter until he talked.` |
| `s19_e6_plate.png` | B | E6 plate after E5: `Give Ruth's letter to Nathan / Ride to the transmitter tower at the edge of town — 42 m`. |
| `s20_e6_journal_e1_e5_done.png` | B | Journal after E1–E5: NOW E6, last 3 beats E5, E4, E3, choices in the player's words. |
| `s19_reload_journal_top.png` | A reload | Journal after a page reload: E8 NOW, last 3 beats with rewards, ledger; body scrolls, close pinned. |
| `s20_reload_journal_ledger.png` | A reload | Same journal scrolled to the ledger: all four choice lines, close still pinned. |
| `ff01_e6_plate_nathan_gone.png` | FF | Nathan dead: plate `Read the transmitter repair notes in the cabinet — 2888 m`, signal `Transmitter cabinet · repair notes`; guide chip has no distance. |
| `ff02_e6_journal_nathan_gone.png` | FF | Journal fail-forward view on E6. |
| `ff03_e6_plate_della_gone.png` | FF | Della dead: plate `Read the chalkboard job at the Last Stop — 73 m`, signal `Chalkboard at the Last Stop`. |
| `ff04_e6_card_transmitter.png` | FF | E6 completion card, transmitter outcome: `The tower still stands`; 3 chits, 2 cloth, 1 parts, trust nathan +1. |
| `ff05_e7_plate_council_gone.png` | FF | E7 plate `Defend Rogersville / Swing at the Hallows in the square — 31 m` with the council dead. |
| `ff06_e7_card_council_gone.png` | FF | E7 completion card, council-notice outcome: `The notice stays up`; 4 chits, 6 wood, 2 metal, recipe `brace_repair`. |

## Checks

- `node tests/js/missions_test.mjs` → `missions PASS (25 checks)` (shape for all 20 missions, next chains, recipe ids, fail-forward text never names a person, one step + one true distance for every early stage, E1 plate off, grant in one call, idempotent completion, recipe/trust/story outcome, JSON reload round trip, old-save normalize, ledger text for every radio/NPC/hunter-beat choice, journal model cap of 3, shipped wiring guards).
- `node tests/js/fun_smoke_test.mjs` → **10 passed, 1 failed** (`late-use-no-choice`, the only known failure in `fun_smoke_known_failures.json`; F2 added 5 checks and none is a known failure): `f2-journal-opens`, `f2-completion-card-fits`, `f2-plate-one-step`, `f2-no-competing-distance`, `f2-fail-forward-names-thing`.
- `node tests/js/fun_smoke_test.mjs --selftest` → `selftest OK: all checks pass when the regressions are fixed`.
- `python3 -m pytest tests -q` → **190 passed, 1 skipped** (F1 was 189 passed, 1 skipped; +`tests/test_f2_missions.py`).
