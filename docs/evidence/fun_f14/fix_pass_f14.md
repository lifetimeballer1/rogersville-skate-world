# F14 fix pass — queued cues now flush at the unlock tap

Branch `f14-sound`, working tree (off `c9002de9`). Probe: `_f14_probe/` (390×844 iframe of a patched copy of `index.html`, coarse-pointer shim), fresh profile (`localStorage.clear()`), real mouse tap on the load screen. The cloud browser is still silent; the sound log and `audioState()` numbers stand in for listening.

## Finding (from `playtest_f14.md` §2)

After the first real tap unlocked audio (`locked: false, ctxState: 'running', playing: true`), the ring log kept the three `locked-queued` rows, `queued` still read 3 and no `flushed-after-unlock` row appeared for 4.6 s.

## Root cause

`f14SyncUnlock()` was only called from `rollSound()` (the play-loop frame tick) and from the top of `f14Fire()`. On the title / load screen neither runs, so the gate's `unlock()` was never called at the moment audio actually unlocked. The gate's own unit test covered `unlock()`, so headless was green while the page stayed stuck.

A second gap showed up in the first live re-check: once the flush ran at the tap, `playCue` returned `played: false` because the foley pack had only just started decoding (`loadFoley()` runs inside `unlock()`).

## Change

- `web/game_audio.js`: `onUnlock(fn)` listener list; `unlock()` marks the flip (`flipped`) and calls the listeners once when `unlocked` becomes true. `onUnlock` is exported on the engine.
- `web/game.js`: `ensureGameAudio()` registers `gameAudio.onUnlock(() => f14SyncUnlock())`; `f14SyncUnlock()` logs queued cues the gate drops (expired / cooldown) to the page sound log, and plays the flushed cues through `f14PlayFlushed()` which waits for `gameAudio.foley().ready` (bounded, 24 × 125 ms) before calling `f14PlayClip(k, { reason: 'flushed-after-unlock' })`.
- Tests: `tests/js/f14_sound_test.mjs` → **329 checks** (was 309): engine listener wiring, game listener wiring, dropped-cue logging, foley-ready wait, and a behaviour block (three queued → unlock flushes in order → queue empty → same cue deduped → cooldown holds → plays after cooldown → a later unlock flushes nothing). Smoke `f14-event-map` also checks the unlock listener wiring (65/65, selftest OK).

## Live re-check (390×844, fresh profile, real tap)

| step | `audioState()` | sound log |
|---|---|---|
| fresh, no gesture | `locked: true, ctxState: 'none', queued: 0, playing: false` | `radio-new`, `mission-done`, `dawn` → `locked-queued`; `ending` → `locked-dropped` (queue max 3); played rows 0 |
| before the tap | `queued: 3` | — |
| real tap on the load screen (195, 420) | `locked: false, ctxState: 'running', queued: 0, playing: true` | three `flushed-after-unlock` rows at t=4.21 (0.33 s after the tap), **`played: true`**: `foley/radio_static_crackle.mp3`, `house_place.mp3`, `door_creak.mp3` |
| `radio-new` fired right after | — | `ok` (played) then `inflight` (dropped) |
| `radio-new` after its 700 ms cooldown | — | `ok`, `played: true` |

Shot: `f14_fix_unlock_flush.png` (390×844, game started after the tap, arrival card up).
