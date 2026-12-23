# F14 — sound that carries information: evidence index

- `_hooks.md` — event map, mix numbers, hooks, evidence script (by the F14 coder).
- `playtest_f14.md` — phone-rig playtest at 390×844: sound log table, pre-unlock rows, duck numbers, dedupe, haptics on/off, limits. States plainly that the cloud browser is silent.
- `sound_log.json` — the full ring log (21 rows) + pre-unlock rows and the after-unlock observation.
- `playtest_state.json` — duck rows, haptics on/off numbers, dedupe rows, options panel numbers.
- `f14_duck_card_open.png` — help card open at 390×844 (HUD hidden by the modal rule), ambience ducked -4 → -22 dB.
- `f14_haptics_off.png` — Pause → Options panel with Haptics Off at 390×844.
- `fix_pass_f14.md` — unlock-flush fix: root cause, the engine `onUnlock` listener, the foley-ready wait, live numbers (before/after the real tap, flush rows, post-flush dedupe).
- `f14_fix_unlock_flush.png` — 390×844 state right after the first real tap unlocked audio (game started, arrival card), with the three flushed rows in the sound log.
