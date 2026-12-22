# fun_f8 evidence

- `playtest_f8.md` — browser run at 390×844: L1–L6 through real Use taps and card buttons (no `anywhere: true`), card-fit numbers, health at the Pike stop, the 4 resolve branches, issues found.
- `playtest_state.json` — raw dumps per beat (cards, rects, button sizes, state).
- `resolve_branches.json` — the 4 resolve choice dumps.
- `_hooks.md` — hooks and script from the code pass.
- Screenshots (390×844): `f8_l1_toll_seal_prop.png`, `f8_l1_mission_card.png`, `f8_l2_checkpoint_card.png`, `f8_l2_no_chits_failforward.png`, `f8_l2_mission_card.png`, `f8_l3_pike_card.png`, `f8_pike_scene_no_health_lost.png`, `f8_l4_bounty_card.png`, `f8_l5_ledger_open_card.png`, `f8_l5_ledger_choice_no_letter.png`, `f8_l5_tell_nathan_card.png`, `f8_l5_after_tell_nathan_resolve_card.png`, `f8_l6_resolve_card.png`, `f8_l6_ending_card.png`, `f8_ending_families.png`, `f8_ending_cut.png`, `f8_resolve_leave_stuck.png`.
- Issues found in the browser: resolve `leave` branch dead (mapped to `pike-leave`); Ruth reveal and NATHAN · RUTH radio cards are closed in the same click by `openLateChoiceCard()`; radio-card dismiss buttons are 44 px.
- fix_pass_f8.md — browser re-check of the 3 F8 fix-pass bugs (Ruth reveal visible, NATHAN·RUTH scene visible, Leave the road ends the story)
