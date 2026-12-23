# F16 evidence — real-device polish, save recovery, accessibility, performance (390×844 phone rig)

Branch `f16-polish` (off F15 `9e8be80c`), working tree, nothing committed by the
evidence run. Probe: `_f16_probe/` symlink + patched copy of `index.html`
(coarse pointer), `wrap.html` 390×844 iframe, `python3 -m http.server 3019`,
fresh profile (`localStorage.clear`), real mouse clicks for Begin / card buttons
/ Ride on / Options / reset buttons; hooks only set pre-state or read state.
Viewport set with `page.setViewportSize({width:390,height:844})`; every shot is
the 390×844 game area (the cloud tab is taller, so the lower ~200 px of the
full-page capture is the dark outside-iframe area). Probe folder deleted, port
3019 server stopped, root `index.html` untouched.

Every number below was read in the live page. `_hooks.md` holds the script.

## 1. Corrupt, half-written, future and backup saves (live, real clicks)

| Case | Blob written to `rsw.survival.v2` | Kept copy after reload | Message read in the page | Fresh state | Shot |
|---|---|---|---|---|---|
| Garbage | `{{{ not json at all` (no `.bak`) | `.broken` = `{{{ not json at all` (`.bak` also gets the raw blob) | `Save could not be read — a copy was kept and a fresh run started.` | day 1, `06:00`, arrival card `DAY 1 · THE QUIET` | `f16_corrupt_garbage.png` |
| Half-written | good v2 save (2864 chars) cut to 1432 chars, no `.bak` | `.broken` = the truncated blob | `Save could not be read — a copy was kept and a fresh run started.` | fresh run | `f16_corrupt_halfwritten.png` |
| Future version | `{"version":99,"day":3,"flags":{}}` (no `.bak`) | `.newer` = `{"version":99,"day":3,"flags":{}}` | `Save is from a newer version — a copy was kept and a fresh run started.` | fresh v2 save written (day 1, new seed) | `f16_corrupt_future.png` |
| Backup restore | main `{{{ broken main`, `.bak` = good v2 save (2864 chars) | `.bak` kept; `.broken` not written | `Main save was damaged; restored the last good backup.` | profile restored from backup (day 1 HUD `06:01 DAY 1`) | `f16_corrupt_restore.png` |

Old-shaped save spot check: `{"version":2,"seed":1,"day":3,"flags":{"story":{"early":"hunter-dead","samTrust":2},"midLate":{"v":1,"mid":"kinship"}}}`
loaded with **no message**, saved day 3 kept, mid arc migrated `kinship → brothers`
(v2), late `none`, guide taught flags `stick/go/use` true, options defaults,
consequences defaults (checkpoint toll, no posters, neutral council, quiet heat,
courier closed, note job open).

**Findings on the corrupt-save messages (not edited here — see §6):**

1. **The message is hidden under the arrival card, and its 4 s timer runs while
   hidden.** When the message toast is fired (at Begin), the arrival card is up
   and `body.card-open #rsw-survival-hud .sh-toast { display:none !important }`
   (F13 modal rule) hides it: measured `#sh-toast` `{on:true, disp:'none', w:0,
   h:0}` with body `…card-open`. It only appears after a real tap on `Ride on`
   (measured `{on:true, disp:'flow-root', op:'1', w:195, h:57, x:98, y:292}`).
   If the player reads the arrival card for more than 4 s, the timer has already
   removed `sh-on` and the message never shows.
2. **When the arrival card closes, the onboarding toast replaces the message.**
   Observed on the future-version rerun: right after the `Ride on` tap the toast
   text was `Scavenge, build, survive the night swarm.` (same single `#sh-toast`
   slot), not the save message.
3. **The message is clipped mid-sentence.** F13 sets the phone toast to
   `-webkit-line-clamp: 2`; the toast renders **195 px wide, 57 px tall, 15 px
   font** → the 61-character message is cut: `f16_corrupt_garbage.png` shows
   `Save could not be read — a copy wa…`. The backup-restore message (`Main save
   was damaged; restored the last good backup.`, 51 chars, 195×57) is the same.

So the storage behaviour is correct (copy kept, `.broken`/`.newer` written, sane
fresh or restored state, plain text produced), but on a phone the plain message
is hidden behind the arrival card and then cut at two lines.

## 2. Resets (live, real clicks)

| Reset | Button | Before | After | Shot |
|---|---|---|---|---|
| Story only | Options row `#f16-reset-story` 104×50 at (308, 522), label `Reset` → first tap `Tap again` (`f16-armed`) → second tap runs | mid `brothers`, options `textSize: large`, keys `rsw.guide.v1`, `rsw.survival.v2` | mid `none`, options kept `large`, inventory unchanged, toast `New game — story reset. The yard and the town stay.`, keys include `rsw.options.v1` + `.bak` | `f16_reset_story_only.png` (pause overlay after the reset; the toast sits in the HUD layer under the pause overlay) |
| Full reset | Options row `#f16-reset-all` 104×50 at (308, 579) → `Tap again` → runs and reloads | keys `rsw.guide.v1`, `rsw.options.v1`, `.bak`, `rsw.survival.v2` | page reloaded to the title (`Begin · Survival`, body `rsw-touch`), options back to defaults (`textSize: normal`), `.bak` gone, guide/options/save recreated fresh | `f16_full_reset.png` |

## 3. Accessibility (live)

### Text size Large (`opt-text-large`)
- HUD: goal plate **15 → 17 px**, week chip 16 → 14 px, prompt 15.5 px, toast **18 px**.
- Journal: kicker 12 px, beat line **18 px**, close 18 px; sheet 390×844.
- Options: row label **19 px**, heading 18 px; panel 360×517 at y 164..680, `scrollHeight 515 = clientHeight 515` (no scroll), 8 buttons all **50 px**.
- Shots `f16_text_large_hud.png`, `f16_text_large_journal.png`, `f16_text_large_options.png`.

### Contrast (screenshot pixels at 390×844; WCAG 2.x ratio)
| Element | bg → text | Ratio |
|---|---|---|
| HUD haul/clock row (8,8 330×34) | (236,223,191) → (46,36,25) | **11.48** |
| HUD clock plate (228,48 154×62) | (255,248,230) → (33,28,20) | **15.97** |
| Radio card label `WHAT AM I MEANT TO DO?` | (140,58,34) → (247,239,216) | **6.67** |
| Radio card line | (241,230,202) → (43,33,24) | **12.68** |
| Radio card whole | (244,234,211) → (9,6,1) | **16.91** |

Computed-style reads of the HUD plate and radio line returned 1.3–1.4:1 because
the paper backdrop is drawn behind the text (child/pseudo element), not as the
element's own background — those DOM reads are not contrast measures. The
25-pair table lives in `docs/design/F16_ACCESSIBILITY.md` and is asserted by
`tests/js/f16_polish_test.mjs`; the five rows above are independent live pixel
samples.

### Reduced motion (`opt-reduce-motion`)
- Off: `#rsw-action-flash` opacity 0, transition **0.18s**; `#rsw-hit-edge` animation `none`.
- On (body class `opt-reduce-motion`): flash transition **0s**, opacity 0; hit-edge animation `none`.
- The live hook `__rsw.applyDamage(1, 9999, 9999)` is the base-piece damage path and
  did not fire a live hit flash, so no live flash frame was captured. The kill
  of shake and flashes is proven by the headless guards (`actionFlash` early
  return, `hitEdgeFlash` guard, `gameJuice.setReducedMotion`) in the F16 test plus
  the computed transition change above. Shot `f16_reduce_motion_on.png`.

### Haptics (vibrate stubbed to a counter; no vibration hardware in the cloud)
- On: `hapticEvent('hit')` `[12]`, `hapticEvent('breach')` `[30,40,30]` → **2** vibrate calls.
- Options haptics Off: `options().haptics === false`, `hapticEvent('hit')`/`('breach')` → **0** calls, log `{on:false, pattern:null, fired:false}`.

### Left-handed + large stick (`opt-left opt-stick-large`)
| Control | Default | Left + large |
|---|---|---|
| Stick | 10,512 110×110 | **242,484 138×138** |
| Go | 316,770 64×64 | 10,770 |
| Use | 328,658 48×48 | 14,658 |
| Help `?` | 334,312 46×46 | 10,312 |
| Pause | — | 346,7 36×36 |

`__rsw.layoutAudit()` → `{ok:true, overlaps:[], checked:15}`. Shot `f16_left_hand_390.png`.

## 4. Performance (cloud browser, 390×844)

Full numbers in `perf.json`.

| Measure | Value |
|---|---|
| Load: response / DOMContentLoaded / load | 1412 / 4802 / 4805 ms |
| First input delay (real tap on `Begin · Survival`) | **321 ms** |
| Memory (heap used) before tap → after samples | 775.7 MB → 883.42 MB (limit 4192 MB) |
| Town sample (Highway 72 strip, 2150,-2645), 8.1 s | 26 frames, avg **312.6 ms** (3.2 fps), p50 282.2, p95 343.2, max 1201.5, 25 long frames |
| Raid sample (1205, lot claimed, `raidEvent('raider',5)`, banner `Raiders are prowling your empty base.`, 1 raider), 8.2 s | 18 frames, avg **456.2 ms** (2.2 fps), p50 456.2, p95 605.2, max 630.3, 17 long frames |

- `raidEvent('raider', 5)` returns **false** on a fresh save with no claimed lot
  (the first "raid" sample was actually an idle raid); it starts only after
  `baseBuild().claimLot(baseBuild().getLot())`.
- `__rsw.perfInfo().boot` returned **null** in the live page (the hook doc says
  `boot:{marks,…}`), so the `f16:playable` mark was not read through the hook.
- **What a real phone will differ on:** the cloud browser is a headless software
  renderer at 2–3 fps, so the ms/fps numbers are a relative measure only (the
  raid sample costs ~1.46× the per-frame time of the strip sample). Frame rate,
  thermal behaviour, battery, real network load and real first-input delay can
  only be measured on a phone — `docs/design/F16_DEVICE_TEST_SHEET.md`. Load
  timings and the JS heap shape are the closest to meaningful here, and even the
  heap is inflated by the software renderer (~800 MB).

## 5. Not verified here / TEST-ONLY

- Frame rate, thermal, battery, memory and FID on a real iPhone: device sheet only.
- Audio on a phone speaker, vibration hardware, notch/safe areas with real
  insets, backgrounding/return: device sheet only.
- A live hit flash frame under reduced motion (headless guards + computed
  transition 0.18s → 0s only).
- Contrast on the journal, options and dialogue cards by pixels (design table +
  headless test only).
- 360×780 not re-run this pass; only 390×844.

## 6. Findings to fix (root cause, for the code owner)

> Fix pass: findings 1 and 2 are FIXED and re-checked live. See `fix_pass_f16.md`
> for the numbers and the new shots (`f16_fix_corrupt_garbage.png`,
> `f16_fix_corrupt_future.png`).

1. **Save-load messages are hidden and overwritten on a fresh start.** — FIXED (held until no card is open, wide notice toast, onboarding queues behind).
   - `web/game.js` shows `profileLoadErrors` as `hud.toast(message, 4)` at
     Begin, but the arrival card opens at the same moment and F13
     `body.card-open #rsw-survival-hud .sh-toast { display:none !important }`
     hides the toast while its timer runs; when the card closes the onboarding
     toast overwrites the single toast slot.
   - Fix direction: show the load message after card close (or as a radio card /
     a sticky line) and start its timer then; give it priority over the
     onboarding toast.
2. **Toast clamp cuts the message.** — FIXED (`.sh-toast-notice`: 320 px wide, no clamp, 55 = 55 px). F13 `-webkit-line-clamp: 2` at a measured
   195 px toast width clips the 51–61 character save messages mid-sentence.
   Fix direction: let these lines use the full `min(84vw, 320px)` width and/or a
   shorter message (`Save could not be read — fresh run started.`) that fits two
   lines at 320 px.
3. Hooks (non-game): `__rsw.perfInfo().boot` is null; `raidEvent('raider', day)`
   needs a claimed lot — document in `_hooks.md` or make the hook claim.
