# F12 — evidence index (390×844 phone rig)

- `playtest_f12.md` — the run: §1.2 first-10-minutes marks, highlights, help card, options, findings, not verified.
- `playtest_state.json` — measured numbers, text and rects from the run.
- `_hooks.md` — probe hooks and the script used.

## Shots

| file | what it shows |
|---|---|
| `f12_min0_1_arrival.png` | arrival card `DAY 1 · THE QUIET` (Read Ruth's letter / Ride on) |
| `f12_min0_1_letter.png` | Ruth's letter card, settled (close `Back to the road` in view) |
| `f12_min0_1_board.png` | board step done, plate `Find a loot spot`, one line only |
| `f12_min1_3_cache_prompt.png` | first cache prompt `TAP USE · Search the First cache` |
| `f12_min1_3_cache.png` | cache + prompt, HUD haul row and clock |
| `f12_min3_6_plate.png` | at 1205, plate `Claim the white house at 1205`, pill `Claim this lot` |
| `f12_min8_10_lot.png` | lot after claim, plate `Barricade the front door` |
| `f12_min8_10_built.png` | build panel with the barricade applied |
| `f12_min3_6_radio.png` | lot state after closing build (no call card on screen) |
| `f12_free_roam_guide.png` | guide plate returns in free roam (`guide-on`) |
| `f12_teach_stick.png`, `f12_teach_go.png`, `f12_teach_use.png`, `f12_teach_sneak.png`, `f12_teach_dodge.png`, `f12_teach_build.png` | each control's 1.5 s `.sh-teach` highlight on the real button |
| `f12_teach_reload_state.png` | after reload: all six taught, no highlight refires |
| `f12_help_mission1.png`, `f12_help_mission2.png`, `f12_help_mission3.png` | help card answering L1, M4, L2 with one line each |
| `f12_help_over_card.png` | help card up: help button, guide and highlights hidden |
| `f12_options_panel.png` | options panel (5 rows + Done, 50 px buttons) |
| `f12_opt_left_handed.png` | options: left-handed On |
| `f12_opt_stick_large.png` | options: stick size Large |
| `f12_opt_haptics_off.png` | options: haptics Off |
| `f12_opt_reduce_motion.png` | options: reduced motion On |
| `f12_opt_text_large.png` | options: text size Large |
| `f12_opt_left_handed_live.png` | in-world: stick right, orbs left |
| `f12_opt_after_reload.png` | after reload: all five options kept, layout still left-handed/large |
| `f12_letter_fit_check.png` | letter card fit measurement (settled) |

## Fix pass (`fix_pass_f12.md`)

- `fix_pass_f12.md` — the one-plate CSS fix, the build panel fix, the minute 6–8 run, §1.2 marks.
- `f12_fix_one_plate.png` — story beat, one plate only (`Find the boy who looks like Eli … — 527 m`), guide hidden.
- `f12_fix_free_roam_guide.png` — free roam, one plate only (guide step `SURVIVE UNTIL MORNING | Step 6 of 12`), free-roam story plate hidden.
- `f12_fix_build_panel.png`, `f12_fix_build_panel_after_tap.png` — House tab at scrollTop 0 (panel 378×500 at y 336..836, House actions 684..730) before and after the real Barricade tap (`Front door Makeshift 100/100`, `Upgrade`).
- `f12_p10_cond1.png` (arrival card), `f12_p10_cond1_letter.png`, `f12_p10_cond1_board.png` — 0–1 min.
- `f12_p10_cond2_cache_prompt.png`, `f12_p10_cond2_cache.png` — 1–3 min (`Found 1 fuel · Uncommon`, `HAUL 1 · AT RISK 1`, `06:15 DAY 1`).
- `f12_p10_cond3_plate.png` — 3–6 min plate (`Find the voice on the radio … 399 m`; pre-fix guide overlap visible).
- `f12_p10_cond4_clearing.png`, `f12_p10_cond4_read_sign.png`, `f12_p10_cond4_read_note.png`, `f12_p10_cond4_choice_prompt.png`, `f12_p10_cond4_trap_set.png`, `f12_p10_cond4_loud_watcher_turns.png`, `f12_p10_cond4_after_turn.png` — 6–8 min clearing choice (shepherd sign, bait radio note, `Set your trap` → `hunter-coming`).
- `f12_p10_cond5_build_panel.png`, `f12_p10_cond5_built.png` — 8–10 min (panel, Barricade real tap applied).
- `f12_p10_e1_card.png`, `f12_p10_e2_card.png` — E1 / E2 completion cards.
