# F3 evidence — early arc mission pass (E1–E8)

- `playtest_f3.md` — playtest record: what was done, what was seen in the browser, what is proven only by test.
- `playtest_state.json` — state dump per beat: mission id, plate text, reward log row, ledger line, scene state; plus the fail-forward run.
- Screenshots: 390×844 PNG of the game iframe (`Page.captureScreenshot`, clip `{x:0, y:0, width:390, height:844}`), taken in the Freebuff cloud browser on a cache-busted copy of `index.html` (`/_f3_probe/`, symlinks to the same files; removed after the run).

## Run A — fresh profile, caught hunter, E1 → E8

| Beat | Screenshots |
|---|---|
| E1 | `s01_e1_arrival.png`, `s02_e1_letter_radio_locked.png`, `s03_e1_radio_help.png`, `s04_e1_card.png` |
| E2 | `s05_e2_plate.png`, `s06_e2_radio_help2.png`, `s07_e2_card.png` |
| E3 | `s08_e3_card.png`, `s09_e3_shepherd_sign_card.png`, `s10_e3_bait_radio_note_card.png` |
| E4 | `s11_e4_plate_hide_spot.png`, `s12_e4_hunter_entry_cone_hide_spot.png`, `s13_e4_card.png`, `s14_e4_patrol_cone_escort.png` |
| E5 | `s15_e5_town_plate.png`, `s16_e5_hunter_dialogue_town.png`, `s17_e5_silent_plate.png`, `s18_e5_beat_dialogue.png`, `s22_e5_card.png` |
| E6 | `s23_e6_watcher_card.png`, `s24_e6_watcher_rig.png`, `s25_e6_nathan_dialogue.png`, `s27_e6_della_dialogue.png`, `s28_e6_card.png` |
| E7 | `s29_e7_defend_hollow_counter.png`, `s30_e7_council_stage.png`, `s31_e7_council_dialogue_names.png`, `s32_e7_sabotage_generator.png`, `s33_e7_repair_cost_label.png`, `s34_e7_power_lights_on.png`, `s35_e7_card.png` |
| E8 | `s36_e8_build_hint.png`, `s37_e8_yard_barricade_light.png`, `s38_e8_card.png`, `s39_journal_early_done.png` |

## Fail-forward run (fresh profile, hunter killed, contacts dead, no cache opened)

| Beat | Screenshots |
|---|---|
| E1–E3 | `ff00_e1_card.png` |
| E4 dead | `ff01_e4_dead_card.png` |
| E5 dead-hunter step | `ff02_e5_slate_plate.png`, `ff02b_e5_note_plate.png`, `ff03_e5_dead_card.png` |
| E6 contacts dead | `ff04_e6_plate_nathan_gone.png`, `ff05_e6_card_fallback.png` |
| E7 council missed | `ff06_e7_plate_council_gone.png`, `ff07_e7_council_notice_card.png`, `ff08_e7_e8_plate_home.png` |

## Read this with the shots

- `s16`/`s18` show the hunter dialogue behind the queued E4 completion card (the cloud browser opened the card on top while the dialogue was still open). The dialogue text and choices are in `playtest_state.json`.
- `s23_e6_watcher_card.png` is the watcher card; the week banner `ONE WEEK TO PREPARE · 7 DAYS LEFT` is visible in `s22_e5_card.png` and `ff03_e5_dead_card.png`.
- `ff03_e5_dead_card.png` shows the E5 card with the default "More hunters are coming…" line: the E5 dead/escaped outcome lines were added in `missionOutcomeToken` after this walk and are proven by `tests/js/f3_early_arc_test.mjs`.
- Audio, the patrol cone catching Eli, the edge Hallow turning and the per-hit toast lines are proven by test, not by a browser screenshot (see "not_proven_here" in `playtest_state.json`).
