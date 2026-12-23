# F16 evidence index (390×844 phone rig)

- `playtest_f16.md` — what was seen in the live page: corrupt/future/backup saves, resets, accessibility, performance, findings.
- `playtest_state.json` — exact values read in the page (messages, keys, font sizes, contrast pixels, haptics, left-hand rects, findings).
- `perf.json` — load, FID, memory, town and raid frame-time samples with caveats.
- `_hooks.md` — probe hooks and the measurement scripts.

Shots:
- Save recovery: `f16_corrupt_garbage.png`, `f16_corrupt_halfwritten.png`, `f16_corrupt_future.png`, `f16_corrupt_restore.png`
- Resets: `f16_reset_story_only.png`, `f16_full_reset.png`
- Text size Large: `f16_text_large_hud.png`, `f16_text_large_journal.png`, `f16_text_large_options.png`
- Reduced motion: `f16_reduce_motion_on.png`
- Left-handed + large stick: `f16_left_hand_390.png`
- Fix pass (save notices): `f16_fix_corrupt_garbage.png`, `f16_fix_corrupt_future.png` (see `fix_pass_f16.md`)
