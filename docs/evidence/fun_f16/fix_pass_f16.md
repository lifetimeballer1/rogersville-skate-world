# F16 fix pass — save-recovery notices readable on the phone

## Root cause (findings 1 and 2 of `playtest_f16.md`)

- `web/game.js` fired the save message as `hud.toast(message, 4)` at Begin, while
  the arrival card was open. F13's modal rule hides `.sh-toast` under a card, the
  4 s timer ran while hidden, and the onboarding toast then took the single toast
  slot. A player who read the arrival card never saw the message.
- F13's two-line clamp at 195 px cut the 51–61 character messages mid-sentence.

## What changed

- `web/game.js`: F16 notice queue (`f16QueueNotice`, `f16TickNotices`). A notice
  is **held** until no card is open (`f12CardOpen()`), shown in the notice toast
  for 5–7 s of visible time (`f16NoticeSeconds`), and never replaced. A card that
  opens over a notice re-queues it; the onboarding toast queues behind it.
  `profileLoadErrors` and `profileMigrated` feed the queue. Hook
  `__rsw.saveNotice()` reads `{pending, showing, open}`.
- `web/survival_hud.js`: `toast(text, seconds, {notice:true})` adds
  `.sh-toast-notice`; any other toast clears it.
- `web/f13_phone_ui.js`: `body.survival-mode … .sh-toast.sh-toast-notice` is
  `min(84vw, 320px)`, `display:block`, `-webkit-line-clamp:unset`,
  `overflow:visible`, `overflow-wrap:break-word`.
- `web/ids.js`: `SAVE_BROKEN_KEY` / `SAVE_NEWER_KEY` names (from the first pass).

## Live re-check (390×844 coarse probe, fresh profile, real mouse clicks)

| Case | Message (full text on screen) | Toast | Rect | Scroll | Visible time left at capture | Shot |
|---|---|---|---|---|---|---|
| Garbage save (`not json {{{ garbage`) | `Save could not be read — a copy was kept and a fresh run started.` | `sh-toast-notice sh-on`, `display:block`, `line-clamp:none` | x 35, y 292, 320×57 | 55 = 55 (no clip) | 5289 ms | `f16_fix_corrupt_garbage.png` |
| Future-version save `{version:99,day:3,flags:{}}` | `Save is from a newer version — a copy was kept and a fresh run started.` | `sh-toast-notice sh-on` | 320 wide | — | 5962 ms | `f16_fix_corrupt_future.png` |

- Both messages appear right after the arrival card closes (real click on
  `Ride on`), with no card open.
- Backup keys kept the originals: `rsw.survival.v2.newer = {"version":99,"day":3,"flags":{}}`
  (garbage case keeps the blob under `rsw.survival.v2.broken`).
- After the notice ended the slot was empty and no other toast had replaced it.

## Checks (run after the fix)

pytest 204 passed, 1 skipped; smoke 74 checks, 0 failed, `--selftest` OK,
known-failure list empty; f16 642; f13 373; f12 243; f11 217; f7 100.
