# F16 evidence hooks — 390×844 phone rig

Probe: same as F14/F15 (`_f16_probe/` symlink + patched copy of `index.html` for coarse pointer, `wrap.html` 390×844 iframe, `python3 -m http.server 3019`, pv host, load screen fully gone before shots, fresh profile, real taps; hooks only set pre-state). Delete the probe folder after the run.

## New hooks (read-only probes + save-state setters)

| Hook | Returns / does |
|---|---|
| `__rsw.perfStart(label)` | Starts a frame-time sample (rAF deltas). |
| `__rsw.perfStop(label)` | Stops it → `{label, frames, ms, avgMs, p50Ms, p95Ms, maxMs, fps, longFrames}` and stores it in `perfInfo().samples[label]`. |
| `__rsw.perfInfo()` | `{fidMs, nav:{responseMs,dclMs,loadMs}, memory:{usedMB,totalMB,limitMB}|null, boot:{marks,T_title,T_peds,T_world}, samples}`. `boot.marks` has `f16:playable` (end of boot). |
| `__rsw.resetStory()` | Same as the Options "Reset story only" button (`newGameStory()`): story, arc, wanted, choice ledger, post-game, F15 finds reset; base, inventory, storage, settings, guide, blueprints, starter car kept. |
| `__rsw.fullReset()` | Same as Options "Full reset": clears `rsw.survival.v2`, `.bak`, `.broken`, `.newer`, `rsw.guide.v1`, `rsw.options.v1`, `rsw.rider`; resets story + options to defaults; reloads the page. World data files are never touched. |
| `__rsw.options()` / `__rsw.setOption(name, val)` | Existing F12 hooks (read / write the five options). |
| `__rsw.teachState()`, `__rsw.teachControl(id,{force})` | Existing F12 hooks. |
| `__rsw.hapticEvent('hit'|'breach')`, `__rsw.hapticsLog()` | Existing F14 hooks (stub `navigator.vibrate` to a counter first — no vibration hardware in the cloud browser). |
| `__rsw.layoutAudit()` | Existing F13 hook (`{ok, overlaps, checked}`). |

Reset buttons in the live page: `#f16-reset-story` and `#f16-reset-all`, inside `#f12-options .f12-opt-card`, above `#f12-opt-done`. Two-step: first tap turns the button to `Tap again` (class `f16-armed`), second tap within 4 s runs it.

## Script A — corrupt save, future save, reset

```js
// Garbage save
localStorage.setItem('rsw.survival.v2', '{{{ not json');
location.reload(); // load screen; after the first tap: toast "Save could not be read — a copy was kept and a fresh run started."
// read: localStorage.getItem('rsw.survival.v2.broken') === '{{{ not json'
// Half-written save: take a good save JSON and slice(0, n/2) → same message + .broken copy.
// Future save:
localStorage.setItem('rsw.survival.v2', JSON.stringify({version: 99, day: 3}));
location.reload(); // toast "Save is from a newer version — a copy was kept and a fresh run started."; .newer holds the blob
// Good backup + damaged main: set .bak to a good profile JSON, main to garbage → loads the backup, toast "Main save was damaged; restored the last good backup."
```

Shots: `f16_corrupt_save_message.png` (toast), `f16_future_save_message.png`; dump the toast text + the `.broken` / `.newer` values.

Reset:
- Story-only: with a save that has day 6 / story `early` past start / options changed, tap Pause → Options → `#f16-reset-story` twice → toast `New game — story reset. The yard and the town stay.`; read inventory/base/options unchanged and `__rsw.newGame()`-equivalent state; shot `f16_reset_story_only.png`.
- Full reset: Pause → Options → `#f16-reset-all` twice → page reloads; after first tap read `localStorage` keys gone; shot `f16_full_reset.png` (clean day 1) + dump `options()` defaults.

## Script B — migration audit in the live page

Per row of `docs/design/F16_SAVE_MIGRATIONS.md` the test `f16-mig-*` in `tests/js/f16_polish_test.mjs` is headless (old save JSON without the flag → normalize chain → default + kept). For the live spot check: write an old-shaped save (e.g. `{version:2, seed:1, day:3, flags:{story:{early:'hunter-dead', samTrust:2}, midLate:{v:1, mid:'kinship'}}}`) into `rsw.survival.v2`, reload, tap Begin, then read `__rsw.consequences()` / `__rsw.f15()` / `options()`; the old arc stage reads `brothers` (F9 migration), old guide has all controls taught (`__rsw.teachState()`), options default. Shot `f16_old_save_loads.png`.

## Script C — accessibility in the live page

1. Text size: Options → Text size `Large` (or `__rsw.setOption('textSize','large')`) and read computed font sizes + rects for: `#rsw-survival-hud .sh-goal` (16 px), `#toast` (18 px), journal `.jr-beat-line` (18 px), `#f12-options .f12-opt-row span` (19 px), `.sh-radio-line` (18.5 px). With a card open read `rect`, `scrollHeight <= clientHeight`, button heights >= 50 px. Shots `f16_text_large_hud.png`, `f16_text_large_journal.png`, `f16_text_large_options.png`.
2. Contrast (live): read `getComputedStyle(el).color` and background for `.sh-goal`, `.sh-week`, `.sh-prompt`, `#toast`, `.sh-radio-card`, `#npc-dialogue`, `.jr-kicker`, `#rsw-journal .jr-close`, `#f12-options .f12-opt-card`; compare with the F16_ACCESSIBILITY.md table (the headless test checks the same colours in the CSS).
3. Reduced motion: set `reducedMotion` On, then `__rsw.gameJuice` / cause a hit (`raidEvent('raider', 5)` then wait for a hit, or call the flash path via a real action like roof lift/trap) and read `#rsw-hit-edge` class + `animationName` (`none`) and `#rsw-action-flash` opacity (`0`); compare with Off. Shot `f16_reduce_motion_on.png`.
4. Haptics off: stub `navigator.vibrate` counter, `__rsw.hapticEvent('hit')` / `('breach')` with haptics On (2 calls) and Off (0 calls); shot `f16_haptics_off.png`.
5. Left-hand: `__rsw.setOption('leftHanded', true)` (+ stickSize large) → read stick/Go/Use rects, `__rsw.layoutAudit()` `{ok:true, overlaps:[]}`; shot `f16_left_hand_390.png`.

## Script D — performance (cloud browser, 390×844)

```js
// after load, before tapping Begin: read load numbers
const info0 = __rsw.perfInfo();            // nav (responseMs, dclMs, loadMs), boot.marks incl. 'f16:playable'
// first tap → FID is recorded
// town sample: stand downtown (setPlayerPos) and ride a loop for 8 s
__rsw.perfStart('town');  // wait 8000 ms (real frames; ~2 fps in the cloud rig)
const town = __rsw.perfStop('town');
// night raid sample: start a raid and let the real loop run
__rsw.raidEvent('raider', 5);              // or the _hooks of F7/F15 for a raid
__rsw.perfStart('raid');  // wait 8000 ms
const raid = __rsw.perfStop('raid');
const info1 = __rsw.perfInfo();            // fidMs, memory, samples {town, raid}
```

Dump `{info0, info1, town, raid}` to `perf.json`. Note: the cloud browser is a headless software renderer at ~2 fps, so its `avgMs`/`fps` are a relative measure only (compare raid vs town and before/after), not phone numbers. A real phone number needs the device sheet.

## Live sanity pass (coder, 390×844 coarse probe, fresh boot)

- Hooks live: `perfStart/perfStop/perfInfo/resetStory/fullReset` are functions; `#f16-style` is injected.
- Options panel with the two reset rows: panel y 164..680 (h 517), `scrollHeight 515 = clientHeight 515` (fits, no scroll), `#f16-reset-story` / `#f16-reset-all` 104×50 px, labels `Reset` (first tap turns them to `Tap again`), `layoutAudit()` `{ok:true, overlaps:[]}`.
- Perf sample shape works (`perfStart('probe')` 1.8 s → `{frames:4, ms:1935, avgMs:483.83, p50Ms:500.2, p95Ms:522.5, maxMs:911.9, fps:2.1, longFrames:3}`; cloud software renderer ~2 fps); `nav {responseMs:200, dclMs:5994, loadMs:6001}`; `memory {usedMB:813.67}` (software renderer heap, not a phone number). `fidMs` stays `null` until a real (trusted) tap — the evidence run must tap with a real mouse/touch, not `element.click()`.
- Reduced motion On: body has `opt-reduce-motion`, `#rsw-action-flash` opacity `0`, transition `0s`.
- Text size Large in survival: objective plate 15 → **17 px** (the plain F12 rule lost to the survival-phone override; F16 adds `body.survival-mode.opt-text-large …` rules), prompt 15.5 px, week chip 14 px, toast 18 px; Normal: plate 15 px.
