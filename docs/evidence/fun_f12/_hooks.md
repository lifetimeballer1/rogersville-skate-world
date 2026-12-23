# F12 — browser evidence hooks (390×844 phone rig)

Code: `web/f12_tutorial.js` (new), `web/guided_start.js` (v4, folded), `web/game.js` (wiring), `web/touch_hud.js` (haptics), `index.html` (`#options-btn`, `#f12-help-btn`).

## Probe hooks (`window.__rsw`)

| hook | returns / does |
|---|---|
| `guideFreeRoam()` | `true` only in free roam after the early arc + main story (`early==='early-done'` and `midLateArcs.getState().mainDone || late==='late-done'`) |
| `teachState()` | `{ stick, go, use, sneak, dodge, build, active }` — taught flags read from the guide save + the control currently highlighted |
| `teachControl(id, {force})` | shows the 1.5 s highlight on `id` (`stick|go|use|sneak|dodge|build`). Normal call teaches once + saves the flag; `{force:true}` re-shows it without changing the flag (probe only) |
| `openHelp()` | opens the help radio card (`WHAT AM I MEANT TO DO?`) — same as tapping `#f12-help-btn` or the guide `?` |
| `helpAnswer()` | `{ title: 'WHAT AM I MEANT TO DO?', line }` — the exact one-line answer the help card shows now |
| `options()` | `{ v:1, leftHanded, stickSize:'normal'|'large', haptics, reducedMotion, textSize:'normal'|'large' }` |
| `setOption(id [, value])` | toggles (no value) or sets one option; saves to `localStorage['rsw.options.v1']`, applies body classes, returns the new options |
| `openOptions()` | opens the options panel (same as Pause → `#options-btn`) |
| `f12CardOpen()` | `true` while any radio/HUD/dialogue/ending card is up (teach + help pause then) |
| `guide.progress()` (existing) | `{ step, total: 12, homeSiteId, armedDay }` — `guide.stepIndex()` for the 10-minute run |
| `stageMid / stageLate / stageChoiceLedger` (existing) | save-state setters to stage mid/late beats for the help-card probes (not for the first-10-minutes run) |

DOM ids: `#guide-hud` (+ `.guide-on` only in free roam), `#guide-text`, `#sh-goal` (objective plate), `#f12-help-btn` (survival only; hidden under cards/overlays), `#f12-options` (`.open`), `#f12-opt-leftHanded`, `#f12-opt-stickSize`, `#f12-opt-haptics`, `#f12-opt-reducedMotion`, `#f12-opt-textSize`, `#f12-opt-done`, `#options-btn` (in `#pause`), `#sh-radio-card` + `#sh-radio-label` + `#sh-radio-line` + `#sh-radio-dismiss`, `#rsw-stick`, `#rsw-go`, `#rsw-use`, `#rsw-swing`, `#rsw-crouch`, `#rsw-dodge`, `#build-btn` (highlight class `sh-teach`, body `data-f12-teach`), body classes `opt-left`, `opt-stick-large`, `opt-haptics-off`, `opt-reduce-motion`, `opt-text-large`.

## Rig setup (same as F8–F11)

`_f12_probe/`: symlink every root entry except `index.html`; COPY root `index.html` as a REAL file and patch the copy (`@media (pointer:fine){` → `@media (pointer:fine) and (min-width:99999px){`; coarse-pointer `matchMedia` shim in `<head>`); real `wrap.html` with a 390×844 iframe of `index.html`; `python3 -m http.server 3019` background; open `https://pv-9d4fb51623a7-agent37-579dc133-6b6e-47b4-9a93-3b99ab7e5257.freebuff.site/_f12_probe/wrap.html`; frame = frames().find(/_f12_probe\/index\.html/); screenshots via CDP `Page.captureScreenshot` clip 390×844 AFTER the load screen is fully gone (`__rswLoadScreen.dismiss()`, wait `ready gone`). Fresh profile: goto root index on that host, `localStorage.clear()`, goto wrap, wait `window.__rsw` + body `rsw-touch`, click `#survive-btn`. Cloud browser ~2 fps; each preview_playwright call < 110 s; poll inside one `frame.evaluate`.

## A. First 10 minutes, fresh profile, real taps, no outside help

Drive the real flow: Begin (`#survive-btn`) → arrival card (`#sh-arrival-dismiss` / its read button) → Ruth's letter (`#sh-letter-close` / its button) → step on the board → grab the first cache at the 1295 drive (tap `#rsw-use` / `#use-btn` with the prompt on) → ride/walk to 1205 (`setPlayerPos` is allowed ONLY as the stand-in for walking; tap real buttons for every action) → `Claim this lot` → Build → barricade door → this is the story plate now. Take a shot per minute window:
- `f12_min0_1_board.png` (board + objective plate + guide step 1), `f12_min0_1_letter.png`
- `f12_min1_3_cache.png` (haul + clock), `f12_min1_3_plate.png` (one plate line, `#sh-goal` text)
- `f12_min3_6_plate.png` (plate names one place, one verb, true distance; radio `…help…`), `f12_min3_6_radio.png` (help call card)
- `f12_min6_8_choice.png` (a real choice: second cache or turn back; fight or slip)
- `f12_min8_10_lot.png` (at the lot, one thing built, next step on the plate)
Record per step: `#sh-goal` textContent (must be the story/mission line only), `#guide-hud` classList (must NOT have `guide-on`/`guide-chip` while the story plate is live), body classList (no `guide-active`/`guide-hint`), `__rsw.guideFreeRoam()` (false until ending/free roam), `teachState()`. Mark each §1.2 pass condition PASS/FAIL with a note (the 5-of-5 tester conditions cannot be measured by the probe — mark what the harness can prove: riding within 60 s, haul+clock seen, plate read/goes right way, a real choice made unprompted, one thing built + next step readable) and say plainly which parts are probe-observed only.

Free-roam check (guide plate returns): `__rsw.stageMid('mid-done'); __rsw.stageLate('late-done');` then `__rsw.guideFreeRoam()` true and `#guide-hud.guide-on` shows the guide step (if steps remain) with the survival objectives muted; shot `f12_free_roam_guide.png`. Re-stage to early with `__rsw.stageMid('none')` etc. only in a throwaway profile.

## B. Control highlights (1.5 s each, real buttons)

Natural: after the intro cards close, `tickF12Teach` teaches `stick` at ~0.8 s, `go` at ~2.4 s, `use` at ~6 s or on the first prompt, `sneak` ~12 s, `dodge` ~16 s, `build` ~20 s or on opening build mode / claiming the lot. Poll `__rsw.teachState().active` + `document.querySelector('.sh-teach')?.id` every ~150 ms and capture immediately when it changes: `f12_teach_stick.png`, `f12_teach_go.png`, `f12_teach_use.png` (both `#rsw-use` and `#rsw-swing` carry `.sh-teach`), `f12_teach_sneak.png`, `f12_teach_dodge.png`, `f12_teach_build.png`. At ~2 fps a natural 1.5 s highlight can be missed; then call `__rsw.teachControl('<id>', {force:true})` (probe only, no taught change) and capture in the same call. Confirm each shows once: after the natural run `teachState()` has all six true; reload → still all true and no highlight fires again. Shot `f12_teach_reload_state.png` with the state readout.

## C. Help card: three different missions

Tap `#f12-help-btn` (real tap). Card `#sh-radio-card.sh-on` with `#sh-radio-label` = `WHAT AM I MEANT TO DO?`, `#sh-radio-line` = the one-line ask, `#sh-radio-dismiss` `Got it` (50 px). Do it for three missions and read `__rsw.helpAnswer().line` each time:
1. early: stage `investigate` (`__rsw.stageMid('none'); __rsw.stageLate('none')` not enough — use the real early flow or `__rsw` early hooks if present) → e.g. the current E-step ask. Shot `f12_help_mission1.png`.
2. mid: `__rsw.stageMid('brothers')` → M-mission ask. Shot `f12_help_mission2.png`.
3. late: `__rsw.stageMid('mid-done'); __rsw.stageLate('council')` → L3 ask. Shot `f12_help_mission3.png`.
Record the three lines in `playtest_state.json` and confirm each equals the plate's current ask, never contains "no goal". Also open the help card while another card is up: it must not open/stack (`f12CardOpen()` true → tap does nothing).

## D. Options: each changed on screen and kept after reload

Real taps: tap `#pause-btn` → tap `#options-btn` → panel `#f12-options.open` (fits 390×844, rows 56 px, buttons 50 px, Done 50 px). For each option tap its button once and capture before/after:
- `#f12-opt-leftHanded` → body `opt-left`: shot `f12_opt_left_handed.png` (stick bottom-right, orbs bottom-left; read rects of `#rsw-stick`, `#rsw-go`, `#rsw-use` from `getBoundingClientRect()` and check no overlap at 390×844).
- `#f12-opt-stickSize` → body `opt-stick-large`: stick 132×132 (`f12_opt_stick_large.png`, read rect).
- `#f12-opt-haptics` → body `opt-haptics-off`, button reads `Off` (`f12_opt_haptics_off.png`; `__rswHaptic()` false). No vibration hardware in the cloud browser — state that.
- `#f12-opt-reducedMotion` → body `opt-reduce-motion` (`f12_opt_reduce_motion.png`; `getComputedStyle(el).animationName` on a HUD orb/teach ring reads `none`).
- `#f12-opt-textSize` → body `opt-text-large` (`f12_opt_text_large.png`; `#sh-goal` and `#npc-dialogue p` computed font sizes grow).
Record `__rsw.options()` before/after each. Tap `#f12-opt-done`, reload the page, re-enter the game, read `__rsw.options()` and `document.body.className` → all five kept, screen still changed (`f12_opt_after_reload.png`).

## E. Clean at 390×844

Open the help card → `#f12-help-btn` hidden, `#guide-hud` hidden, no `.sh-teach` outline on any control; close the card → they return. Open a card while a teach highlight would fire → `teachState().active` stays null (`f12CardOpen()` true). Never two `.sh-teach` elements at once (both `#rsw-use` and `#rsw-swing` belong to the single "use" control). Screenshot `f12_help_over_card.png` and `f12_clean_390.png`.
