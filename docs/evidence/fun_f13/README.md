# F13 phone UI — evidence index

| file | what it shows |
|---|---|
| `_hooks.md` | probe hooks and the capture script (written by the code pass) |
| `playtest_f13.md` | what was seen, measured numbers, findings, what was not verified |
| `playtest_state.json` | per-card and per-HUD raw measurements (rects, scroll, button sizes, audits) |
| `layout_audit.json` | `__rsw.layoutAudit()` result per card and HUD state (390 and 360); `fix_pass` key = after the fix pass |
| `fix_pass_f13.md` | fix pass: what changed, live re-check numbers at 390×844 and 360×780, shots |

## Shots — 390×844

Cards: `f13_390_arrival.png`, `f13_390_letter.png`, `f13_390_late_seals.png` (L1 toll seal radio),
`f13_390_late_checkpoints.png` (L2 Redrock checkpoint), `f13_390_late_pike.png` (L4 Pike),
`f13_390_late_bounty.png` (L5 bounty poster radio), `f13_390_late_ledger.png` (L6 ledger read),
`f13_390_ruth_reveal.png` (Ruth reveal radio), `f13_390_ledger_choice.png`, `f13_390_late_resolve.png`
(L6 resolve), `f13_390_ending.png`, `f13_390_epilogue.png`, `f13_390_credits.png`,
`f13_390_mission_card.png` (F2 `L2 · COMPLETE`), `f13_390_hunter.png`, `f13_390_nathan.png`,
`f13_390_council.png`, `f13_390_sam.png`, `f13_390_search.png`, `f13_390_side_board.png`.

HUD: `f13_390_day.png`, `f13_390_toast.png`, `f13_390_build.png`, `f13_390_pause.png`,
`f13_390_options.png`, `f13_390_map.png`, `f13_390_kit.png`, `f13_390_lot_prompt.png`.

## Shots — 360×780

`f13_360_arrival.png`, `f13_360_day.png`, `f13_360_late_checkpoints.png`,
`f13_360_late_resolve.png`, `f13_360_ending.png`, `f13_360_pause.png`, `f13_360_options.png`.

## Findings (summary; details in `playtest_f13.md`)

1. `#noir-btn` / `#gb-btn` are not in `MODAL_HIDE` → `el2`×`gb-btn` overlap reported while a
   dialogue card is open (33×44 / 33×21.3).
2. Post-game ending card: the free-roam guide plate stays visible (CSS specificity) and is cut
   by the ending card at 390 and 360; `#pause-btn` and the clock also stay up while a card is open.
3. `#bb-action` "Claim this lot" overlaps the stick at the unclaimed 1205 lot (22.5×74).
4. `layoutAudit()` is occlusion-blind → `ok:false` in Pause, Options, Map and Kit even though the
   top layer takes the taps.

## Fix pass shots

`f13_fix_card_modal.png` (resolve card, 5 buttons, corner glyphs/pause/clock hidden, audit ok), `f13_fix_ending_free_roam.png` and `f13_fix_ending_free_roam_360.png` (ending card in free roam, guide plate hidden, audit ok), `f13_fix_claim_pill.png` and `f13_fix_claim_pill_360.png` (Claim pill in the corner opposite the stick, audit ok).
