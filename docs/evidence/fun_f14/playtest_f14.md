# F14 — sound that carries information: phone-rig playtest (390×844)

Branch `f14-sound` (off `c9002de9`, F13 head). Working tree with the F14 code and tests. Probe: `_f14_probe/` (390×844 iframe of a patched `index.html` copy with the coarse-pointer shim), Chromium cloud browser, fresh profile (`localStorage.clear()`). Hook and event map: `_hooks.md`. Dumps: `sound_log.json`, `playtest_state.json`. Shots: `f14_duck_card_open.png`, `f14_haptics_off.png`.

**The cloud browser is silent.** Nothing was heard. What stands in for listening: the sound log (event, clip, bus, gain dB, priority, played/reason), `audioState()` numbers from the live audio graph, the offline gain math in `tests/js/f14_sound_test.mjs`, and the two screenshots. A real phone-speaker listen is still owed (goes to F16 with the real phone). No claim is made that it sounds good.

## 1. Event map and sound log (`sound_log.json`)

All 13 events fired through the real gate and are in the ring log with their clip, bus, gain and priority:

| event | clip (reused from `web/audio/`) | bus | gain dB | prio | source in this run |
|---|---|---|---|---|---|
| mission-open | `ui_tap.mp3` | ui | -15 | 2 | probe-forced |
| mission-done | `house_place.mp3` | ui | -5 | 4 | probe-forced (once while the arrival card was open) |
| radio-new | `foley/radio_static_crackle.mp3` | voice | -2 | 4 | probe-forced |
| radio-old | `radio_static.mp3` | voice | -9 | 2 | probe-forced |
| help-voice | `hollow_growl.mp3` | voice | -7 | 3 | **real tap** on `#f12-help-btn` (help card opened) |
| trap-spring | `foley/crowbar_impact.mp3` | sfx | -2 | 4 | probe-forced |
| chase | `hollow_growl.mp3` | voice | -4 | 4 | probe-forced |
| raid-horn | `car_horn.mp3` | sfx | -2 | 5 | probe-forced |
| breach | `car_crash.mp3` | sfx | -2 | 5 | probe-forced |
| dawn | `door_creak.mp3` | ambience | -13 | 3 | probe-forced |
| toll-horn | `car_horn.mp3` | sfx | -3 | 4 | probe-forced |
| ledger-page | `loot_rummage.mp3` | ui | -12 | 3 | probe-forced |
| ending | `hollow_growl.mp3` | voice | -6 | 5 | probe-forced |

`help-voice` is the only event fired by a real tap in this run (`t=524.61`, played ok). The other 12 were fired with `__rsw.f14Fire(key)` through the real gate because the real routes are slow or need staged state in the cloud browser at ~2 fps. `raidEvent('shelter', 1)` was tried for `raid-horn` and produced no row in this session (the raid did not start from the probe call), so it is listed as probe-forced.

**New sounds: none.** All clips are reused from the existing pack (about 1.1 MB on disk, licences in `web/audio/CREDITS.md` and `web/audio/foley/CREDITS.md`: Mixkit Free License, Freesound CC0, in-repo generated wind). 0 bytes added to the download.

## 2. Pre-unlock silence (`sound_log.json` → `pre_unlock`)

Fresh browser context (no prior gesture), 390×844, before any tap:

- `audioState()` → `{locked: true, ctxState: 'none', queued: 0, playing: false}`; `soundLog()` empty.
- Fired while locked: `radio-new`, `mission-done`, `dawn` → `locked-queued`; `ending` → `locked-dropped` (queue full, max 3); `radio-new` twice more → `locked-queued` (no duplicate entry). Result: `queued: 3, playing: false, played rows: 0`.
- Still `locked: true, queued: 3, playing: false` after 1.5 s.
- Real mouse click on the load screen at (195,400) → `audioState()` `{locked: false, ctxState: 'running', playing: true}`.
- **FIXED in the fix pass (see `fix_pass_f14.md`):** at first the tap unlocked the context but the three queued cues stayed stuck (`queued: 3`, no flush row). Root cause: the flush only ran from `rollSound()` (play loop) and the top of `f14Fire`, never at the unlock itself. Now the audio engine calls an `onUnlock` listener the moment audio first unlocks, the gate flushes there, and the flushed cues play once the foley buffers finish decoding. Live after the fix: locked fires `radio-new`, `mission-done`, `dawn` → `locked-queued` (`queued: 3`), `ending` → `locked-dropped`; real tap → `locked: false, ctxState: 'running', queued: 0`, three `flushed-after-unlock` rows at t=4.21 (0.33 s after the tap) with `played: true` (clips `foley/radio_static_crackle.mp3`, `house_place.mp3`, `door_creak.mp3`). Post-flush dedupe: `radio-new` immediately after → `inflight`; after its cooldown → `ok, played: true`.

## 3. Ambience duck under an open card (`playtest_state.json` → `duck`, shot `f14_duck_card_open.png`)

| state | cardOpen | ambienceDb | musicDb | cueDuck |
|---|---|---|---|---|
| closed (fresh HUD) | false | -4 | -6 | false |
| arrival card open (`DAY 1 · THE QUIET`, 2 buttons 52 px) | true | **-22** | **-18** | false |
| help card open via real tap (`WHAT AM I MEANT TO DO?`) | true | **-22** | **-18** | false |
| important cue while card open (`mission-done`) | true | (base -22) | -18 | **true, 899 ms left** |
| after closing the card (real tap `Got it` / auto-close) | false | **-4** | **-6** | false |

Planned values read from `audioState().planned` while the card was open: `ambience -22, music -18, ambienceDuckDb -18, cardOpen true`. Priority cues (priority ≥ 4) add a further -6 dB ambience duck for 0.9 s (the test checks ambience -28 in that window). The screenshot shows the help card over the world with the HUD hidden by the F13 modal rule.

## 4. Dedupe

- `radio-new` fired, second call right after → `played: false, reason: 'inflight'`.
- `raid-horn` fired at the end of the loop, two repeats right after → both `inflight` (first was still in flight).
- Nothing in the log shows two `ok` rows for the same event inside its cooldown/in-flight window.

## 5. Haptics on / off (`playtest_state.json` → `haptics`, shot `f14_haptics_off.png`)

`navigator.vibrate` was replaced by a counter in the page because the cloud browser has no vibration hardware.

- Options on (Pause → Options; `options().haptics === true`): `hapticEvent('hit')` → log `{kind:'hit', on:true, pattern:[12], fired:true}`; `hapticEvent('breach')` → `{kind:'breach', on:true, pattern:[30,40,30], fired:true}`; vibrate calls **2**, last pattern `[30,40,30]`.
- Real tap on `#f12-opt-haptics`: button text `Off`, `options().haptics === false`, `__rswHaptic()` false.
- Options off: `hapticEvent('hit')` and `('breach')` → log `{on:false, pattern:null, fired:false}`; vibrate calls **0**.
- Haptics restored to on afterwards. Options panel: card 360×403, rows 57 px, buttons 104×50, Done 330×50.

## 6. Not done / limits

- 12 of 13 events were probe-forced through `f14Fire(key)`; real routes were played only for `help-voice` (help button tap), the arrival card, its `Ride on` tap, Pause → Options → Haptics and the card-closing taps.
- Audio was not heard (silent cloud browser). No phone speaker was tested.
- No vibration hardware; haptics proven by the vibrate stub counter and the log.
- Only 390×844; heights below 844 not measured.
- `raidEvent('shelter', 1)` did not start a raid in this session, so `raid-horn`/`breach`/`dawn` real paths were not exercised live.
- Screenshots are the 390-wide game area cropped from a full-page capture (the preview tab viewport was 1024×659; the iframe is 390×844).


## 7. Fix pass (F14 unlock flush — `fix_pass_f14.md`)

The one open observation in §2 is fixed and re-checked live at 390×844 (fresh profile, real tap on the load screen; shot `f14_fix_unlock_flush.png`).

| step | state | sound log rows |
|---|---|---|
| fresh profile, no gesture | `locked: true, ctxState: 'none', queued: 0, playing: false` | `radio-new`, `mission-done`, `dawn` → `locked-queued`; `ending` → `locked-dropped` (queue max 3) |
| before the tap | `queued: 3`, played rows 0 | — |
| real tap on the load screen | `locked: false, ctxState: 'running', queued: 0, playing: true` | three `flushed-after-unlock` rows, **`played: true`**, t=4.21 (0.33 s after the tap) |
| `radio-new` again right after | — | `ok` (played) then `inflight` (dropped) |
| `radio-new` after its 700 ms cooldown | — | `ok`, `played: true` |

Root cause and change: `web/game_audio.js` now exposes `onUnlock(fn)` and calls the listeners once when audio first flips to unlocked; `web/game.js` registers `gameAudio.onUnlock(() => f14SyncUnlock())` in `ensureGameAudio()`. `f14SyncUnlock()` logs queued cues the gate drops (expired/cooldown) as `locked-expired`/cooldown rows, and plays the flushed cues through `f14PlayFlushed()` which waits (bounded, 24 × 125 ms) for the foley pack to finish decoding before playing, so the flushed cues are heard rather than silently skipped. Covered by `tests/js/f14_sound_test.mjs` (329 checks) and smoke `f14-event-map`.
