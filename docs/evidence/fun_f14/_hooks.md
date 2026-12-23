# F14 — sound that carries information: hooks and evidence script

Branch `f14-sound` (off `c9002de9`, F13 head). Everything below is in `web/f14_sound.js` (map + mix + gate), `web/game_audio.js` (buses, `playCue`, card duck) and `web/game.js` (fire sites, haptics, hooks).

## Event map (one place: `web/f14_sound.js` `SOUND_EVENTS`)

| event | clip (reused from `web/audio/`) | bus | priority | gain dB | phone lift dB | cooldown ms | fires in `web/game.js` |
|---|---|---|---|---|---|---|---|
| `mission-open` | `ui_tap.mp3` | ui | 2 | -12 | 0 | 600 | `updateSurvivalHud()` — live mission id on the plate changes |
| `mission-done` | `house_place.mp3` | ui | 4 | -4 | +2 | 300 | `tickMissionCard()` — F2 completion card |
| `radio-new` | `foley/radio_static_crackle.mp3` | voice | 4 | -6 | +3 | 700 | `radioStaticBurst()` — a new radio call |
| `radio-old` | `radio_static.mp3` (offset 0.4, 0.5 s) | voice | 2 | -12 | +2 | 700 | `#pause-radio-btn` tap (Pause → Radio) |
| `help-voice` | `hollow_growl.mp3` (rate 0.58, 1.2 s) | voice | 3 | -10 | +2 | 900 | `showHelpCardNow()` |
| `trap-spring` | `foley/crowbar_impact.mp3` (rate 1.12) | sfx | 4 | -5 | +3 | 500 | `handleSurvivalEvent()` — `trap:triggered` |
| `chase` | `hollow_growl.mp3` (rate 1.15, 0.7 s) | voice | 4 | -7 | +2 | 4000 | `updateSurvivalHud()` — raid line reports a hunter |
| `raid-horn` | `car_horn.mp3` (rate 0.7, 1.3 s) | sfx | 5 | -5 | +3 | 2500 | `handleSurvivalEvent()` — `raid:warn` / `raid:start` |
| `breach` | `car_crash.mp3` (rate 0.9) | sfx | 5 | -4 | +2 | 1500 | `handleSurvivalEvent()` — `raid:breached` |
| `dawn` | `door_creak.mp3` (rate 1.15, 1.1 s) | ambience | 3 | -10 | +1 | 1500 | `DAY N · DAWN REPORT` intro (both call sites) |
| `toll-horn` | `car_horn.mp3` (rate 0.9, 0.9 s) | sfx | 4 | -6 | +3 | 2000 | `openLateChoiceCard()` — Redrock checkpoint card |
| `ledger-page` | `loot_rummage.mp3` (offset 0.25, 0.5 s, rate 1.1) | ui | 3 | -10 | +1 | 700 | `applyMidLateEvent()` — `ledger` |
| `ending` | `hollow_growl.mp3` (rate 0.5, 2.2 s) | voice | 5 | -8 | +1 | 60000 | `showEndingCard()` |

New sound files: **none** — every clip already ships in `web/audio/` (licences: `web/audio/CREDITS.md`, `web/audio/foley/CREDITS.md`: Mixkit Free License, Freesound CC0, in-repo generated wind). Bytes added to the download: 0. The recorded pack on disk is about 1.1 MB.

## Mix (dB, `audio-design`)

- Buses: `master <- sfx 0 dB, ambience -4 dB, ui -3 dB, voice +1 dB, music -6 dB -> comp (-16 dB, 6:1) -> limiter (-3 dB, 20:1)`.
- Master headroom 0.82 = **-1.72 dB**.
- Card open (F13 `body.card-open`): ambience **-18 dB** (to -22 dB) and music **-12 dB** (to -18 dB), ramped 0.18 s. `sfx`, `ui` and `voice` are not ducked — the important cue stays on top.
- Priority cue (priority >= 4) holds a further **-6 dB** ambience duck for **0.9 s**.
- Phone speaker: every cue carries `phoneGainDb` (+0..+3 dB) so a 500 Hz–4 kHz phone speaker keeps it above the low beds. Computed worst case: loudest cue (`raid-horn`, -2 dB after its lift) through master headroom = -3.72 dBFS; plus the bed at -28 dB = about **-3.3 dBFS**, under the -3 dB limiter ceiling. Bed sits about 26 dB under the loudest cue. `f14_sound_test.mjs` checks these numbers.
- The cloud browser is silent. What stands in for listening: `__rsw.soundLog()` (event, time, clip, bus, gain, priority, ducked, played, reason), `__rsw.audioState()` (locked, ambienceDb, musicDb, queued, playing, live `mixState()`), and the offline gain math in the test.

## Hooks (`window.__rsw`)

- `soundLog()` → array of `{event, t (s, 0.01), clip, bus, gainDb, priority, ducked, played, reason}` (ring, last 80). Reasons: `ok`, `cooldown`, `inflight`, `locked-queued`, `locked-dropped`, `flushed-after-unlock`, `unknown`.
- `hapticsLog()` → array of `{kind, t, on, pattern, fired}` (ring, last 60).
- `audioState()` → `{locked, unlocked, ctxState, cardOpen, cueDuck, cueDuckMsLeft, ambienceDb, musicDb, masterDb, mix, planned, queued, muted, playing}`.
- `audioState().mix` → live engine `{cardOpen, importantCue, ambienceDb, musicDb, voiceDb, masterDb}`.
- `f14Events()` → the 13 event keys.
- `f14Fire(key)` → probe only: fires one event through the real gate (returns the log row). Prefer real events; use this only to fill the sound log for events that are slow to reach (e.g. `chase`, `breach`).
- `hapticEvent('hit' | 'breach')` → probe only: runs the real `f14Haptic(kind)` (obeys the Options switch).
- Existing: `gameAudio()`, `gameAudioPlay(kind)`, `openHelp()`, `openOptions()`, `setOption(id, value)`, `options()`, `stageMid`, `stageLate`, `pressUse`, `survival.nightRaid`, `raidEvent(kind, day)`, `base`, `setPlayerPos`.

## Probe setup (390×844, proven in F12/F13)

```
mkdir _f14_probe
for e in *; do [ "$e" = _f14_probe ] || [ "$e" = index.html ] || ln -sfn "../$e" "_f14_probe/$e"; done
cp index.html _f14_probe/index.html        # REAL copy, never a symlink
# patch the copy: @media (pointer:fine){ -> @media (pointer:fine) and (min-width:99999px){
# and add in <head> the matchMedia shim: coarse pointer reports matches:true
# _f14_probe/wrap.html: real file, <iframe src="index.html" style="width:390px;height:844px;border:0">
python3 -m http.server 3019 &              # from the workspace root
# open preview: https://pv-...freebuff.site/_f14_probe/wrap.html
```
Fresh profile: goto root `index.html` on that host, `localStorage.clear()`, goto wrap, wait `window.__rsw` and body class `rsw-touch`, dismiss the load screen (`__rswLoadScreen.dismiss()`, wait until gone), click `#survive-btn`. Frame = `frames().find(/ _f14_probe\/index\.html/)`. Shots: CDP `Page.captureScreenshot` clip 390×844, only after the load screen is gone. Cloud browser ~2 fps; keep each `preview_playwright` call under 110 s, poll inside one `frame.evaluate`.

## Evidence script

1. **Pre-unlock silence:** on the fresh profile, before tapping anything, read `audioState()` → `{locked: true, unlocked: false}` and `soundLog()` → no row with `played: true` (any `mission-open` may be `locked-queued`). Then tap `#survive-btn` (first gesture → `gameAudio.unlock()`): next frame `audioState()` → `{locked: false, unlocked: true}`, the queued row shows `reason: 'flushed-after-unlock'`. Save `preunlock.json`.
2. **Sound log from the playtest:** play the opening through real taps (arrival card, Ruth's letter, claim 1205, build/barricade, fetch the first cache, a mission completion card). After each beat, copy `soundLog()`. Expected rows: `mission-open` on plate changes, `radio-new` when a radio call bursts, `mission-done` at the completion card, `help-voice` when `#f12-help-btn` opens the help card. To fill the remaining events quickly, use real routes where cheap (`raidEvent('shelter'/'hallow'/'raider', day)` → `raid-horn`; trap → `trap-spring`; `stageLate('checkpoints')` + Use at the checkpoint → `toll-horn`; `stageLate('resolve', {ledgerFound:true, nathanChoice:'keep-silent'})` → ledger `ledger-page` → ending `ending`; night → dawn → `dawn`; raid reaching the door → `breach`). `f14Fire(key)` may fill any event still missing; mark those rows `probe-forced` in the dump. Save `sound_log.json` with the full log `{event, t, clip, bus, gainDb, priority, ducked, played, reason}` and a `probe_for_events` list.
3. **Ambience duck under an open card:** with audio unlocked and `cardOpen: false`, read `audioState()` → `{cardOpen:false, ambienceDb:-4, musicDb:-6}` (`mix.ambienceDb` from the engine). Open any card (e.g. tap `#f12-help-btn` or Use at the seal): next frame `audioState()` → `{cardOpen:true, ambienceDb:-22, musicDb:-18}`. Fire an important cue while the card is open (e.g. `f14Fire('mission-done')` or a real `radio-new`): `cueDuck:true`, `ambienceDb:-28` for 0.9 s, then back to -22. Close the card → ambience returns to -4, music -6. Save `duck.json` (`{closed, open, openWithImportantCue, afterClose}`) + a shot `f14_duck_card_open.png` if a visible cue is on screen.
4. **Dedupe:** call `f14Fire('raid-horn')` twice inside the cooldown (or `gameAudio` twice): the log shows the first `played:true, reason:'ok'` and the second `played:false, reason:'cooldown'` (or `inflight`). Save rows in `dedupe.json`.
5. **Haptics on/off:** open Pause → Options; confirm `options().haptics === true`; call `hapticEvent('hit')` and `hapticEvent('breach')` → `hapticsLog()` rows `{on:true, pattern:[12]}` and `{on:true, pattern:[30,40,30]}`; tap Haptics to Off (`setOption('haptics', false)` or the real button `#f12-opt-haptics`) → `options().haptics === false`, `window.__rswHaptic()` false; call `hapticEvent('hit')` and `hapticEvent('breach')` → rows `{on:false, pattern:null, fired:false}`; `navigator.vibrate` call count stays 0 (wrap `navigator.vibrate` in the probe to count calls: with the option off the count must not change). Then turn Haptics back On. Save `haptics.json` and a shot of the Options panel with Haptics Off (`f14_haptics_off.png`).
6. **Dawn + raid (if cheap):** `raidEvent('shelter', 1)` → log row `raid-horn`; let a raider reach the door → `breach`; advance to dawn → `dawn`. Save rows.
7. Clean up: delete `_f14_probe`, stop the server on 3019.

## Write-up

`playtest_f14.md`: the sound log table (event, time, clip, played), whether it was a real fire or probe-forced, the pre-unlock rows, the duck numbers (closed/open/important/after), dedupe rows, haptics on/off rows, and a plain note that the cloud browser is silent — the log, `audioState()` numbers and the offline mix math stand in for listening; a real phone speaker test is still owed (goes to F16 with the real phone).
