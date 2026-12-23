# F12 — browser evidence run (390×844 phone rig, fresh profile)

Branch `f12-tutorial` off `75059b64` (F11 head), working tree uncommitted. Probe: `_f12_probe/wrap.html` (390×844 iframe of a copy of `index.html` with the coarse-pointer shim), fresh profile (`localStorage.clear()`), cloud browser ~2 fps, screenshots via CDP `Page.captureScreenshot` clip 390×844, `captureBeyondViewport:true`.

**Honest notes on the probe:**
- The cloud browser page viewport was 1024×659 by default. The iframe is 844 tall, so the bottom ~185 px of the phone frame was not clickable by a real pointer until the page viewport was enlarged (`setViewportSize 1000×1000`, then back to 1024×659 for the final shots with `captureBeyondViewport:true`). Clicks at y < 659 and DOM `.click()` worked before that. Taps listed as **real tap** were `page.mouse` down/up on the on-screen element; others were DOM `.click()` or game hooks and are marked so.
- The load screen reaches class `ready` after the title and covers the game (`.ls-wrap` z over everything) until `__rswLoadScreen.dismiss()`. Before that first dismiss, the early real taps on `#rsw-use` did not land. Shots taken before the dismiss were checked and retaken where needed.
- The 2 fps cloud browser stretches dt-driven timers in wall time: the 1.5 s `.sh-teach` highlight lasted ~20 s of wall clock between polls. The timer is `TEACH_MS = 1500` of game dt.

## §1.2 The first 10 minutes — pass conditions

| Minute | Condition | Mark | What the run saw | Shot |
|---|---|---|---|---|
| 0–1 | Title → Begin → arrival card → Ruth's letter → board under the feet. 5 of 5 testers riding within 60 s. | **PASS (probe-observed)** | Title → real tap `#survive-btn` → arrival card `DAY 1 · THE QUIET` (Read Ruth's letter 52 px, Ride on 52 px); letter card `Ruth Bell's letter — for Nathan` (settled: panel 12..832, close `Back to the road` 330×52 at y 762..814, body scrolls 687/790); letter closed, `setPlayerPos` to the board (28.1, −632.2) → step 0 done, guide `progress() = {step:1}`, plate `Find a loot spot`. **Tester part (5/5 within 60 s) cannot be measured by the probe.** | `f12_min0_1_arrival.png`, `f12_min0_1_letter.png`, `f12_min0_1_board.png` |
| 1–3 | First cache looted with one tap; player sees the haul and the clock. | **PASS (probe-observed)** | Cache at (14.7, −621.8). Prompt `TAP USE · Search the First cache · QUIET 10 m · find metal, wood, cloth`; Use (`__rsw.pressUse()`, the same call `#rsw-use` makes on pointerdown) → toast `Found 3 wood · Common`, plate `Ride to the white house at 1205`, step 2. Clock `06:34` and `HAUL · AT RISK` row visible in the HUD shots. **The post-loot haul figure was not captured in a shot** (toast + plate change recorded). | `f12_min1_3_cache_prompt.png`, `f12_min1_3_cache.png` |
| 3–6 | Plate names one place, one verb, a true distance in metres; radio crackles "…help…". | **PASS (probe-observed)** | Plate `Find the voice on the radio` / `Ride to the wooded outskirts west of town — 398 m`; mission E2 `The broken "help"` signal line `Bag radio · static …help… · wooded outskirts west of town`; before that `Claim the white house at 1205` and pill `Claim this lot` on the lot. **No radio help card was on screen at the moment of the shot** (the beat showed on the plate + signal line); `f12_min3_6_radio.png` shows the lot state, not a call card. | `f12_min3_6_plate.png`, `f12_min8_10_lot.png`, `f12_min3_6_radio.png` |
| 6–8 | One real choice: loot a second, louder cache, or turn back; fight or slip past. | **PASS (probe-observed) in the fix pass — one half only** | Second fresh-profile run reached the E3/E4 clearing: watcher at the clearing edge (`visible:true, turning:false`), hide spot visible, plate `Set your own trap at the bait radio / Use the bait radio to set your snare — 0 m`; real taps read the `SHEPHERDS' SIGN` and `BAIT RADIO · NOTE` cards quietly (slip past) and then tapped `Set your trap` → stage `hunter-coming`, `Hide spot marked in sage. Stay out of his light.`. **The plan's "second, louder cache" half is not in this build's first 10 minutes:** every loot place on the spawn→1205 route is risk 1 (QUIET, r 10); the nearest LOUD/VERY LOUD place is 1531 m away (measured `listPlaces()`). Open content gap. See `fix_pass_f12.md` §3. | `f12_p10_cond4_clearing.png`, `f12_p10_cond4_read_sign.png`, `f12_p10_cond4_read_note.png`, `f12_p10_cond4_choice_prompt.png`, `f12_p10_cond4_trap_set.png` |
| 8–10 | At the lot, one thing built or placed, next step readable. | **PASS (probe-observed)** | Real tap on the gold pill (`Claim this lot`) → `Lot claimed.`, build panel open, base `turner-1205-white-house`; plate `Barricade the front door`; front door barricaded tier 2 `Mended (160 HP)` (see finding 2: applied through `__rsw.baseHouseBarricade('front_door')`); plate → `Survive until morning`; E1 mission card `1205 is yours … NEXT · E2 Find the voice on the radio`. | `f12_min8_10_lot.png`, `f12_min8_10_built.png` |

**No two competing objective lines:** in every step of the run `#guide-hud` had class `""` (hidden) and body had no `guide-active`/`guide-hint`; `__rsw.guideFreeRoam()` was `false` through the whole early flow. The guide plate returns only in free roam after the story (see below).

## Guide folded — free roam only

`__rsw.stageMid('mid-done'); __rsw.stageLate('late-done')` → `guideFreeRoam() === true`, `#guide-hud.guide-on` visible with guide step text `Survive until morning` (step 5 of 12), story plate `Free roam — the main story stays open`, body `guide-active`. Shot `f12_free_roam_guide.png`.

## Control highlights (1.5 s, real buttons)

Natural: the run naturally taught **stick** (elapsed ~8.6 s after the letter closed; `#rsw-stick`, outline 3 px), **go** (~30.8 s; `#rsw-go`), **use** at the first cache prompt (`#rsw-use` + `#rsw-swing`), **sneak** (`#rsw-crouch`), **dodge** (`#rsw-dodge`) and **build** when the build panel opened after claiming the lot (`#build-btn`). `teachState()` ended `{stick, go, use, sneak, dodge, build all true}`.

Shots: the natural highlight lasts 1.5 s of game time; at ~2 fps the cloud browser it was too easy to miss for a PNG, so the six highlight shots were taken with `__rsw.teachControl(id, {force:true})` (probe only, no taught-flag change). Measured per shot:

| shot | active | element(s) with `.sh-teach` | rect |
|---|---|---|---|
| `f12_teach_stick.png` | stick | `#rsw-stick` | 10,512 110×110 |
| `f12_teach_go.png` | go | `#rsw-go` | 316,770 64×64 |
| `f12_teach_use.png` | use | `#rsw-use`, `#rsw-swing` (one control) | 328,658 48×48 / 272,658 48×48 |
| `f12_teach_sneak.png` | sneak | `#rsw-crouch` | 330,604 46×46 |
| `f12_teach_dodge.png` | dodge | `#rsw-dodge` | 218,716 46×46 |
| `f12_teach_build.png` | build | `#build-btn` | 334,150 46×46 |

Only one `.sh-teach` control at a time: a forced `teachControl` while another was active returned `false` and the active one stayed. After 1.5 s game time: `active: null`, 0 `.sh-teach` elements.

**Teach once + reload:** reloaded the page, real tap `Begin · Survival` (with DOM fallback), resumed at the saved state; `teachState()` all six `true`; polled 5 s → no `.sh-teach` highlight fired (`fired: null`). Shot `f12_teach_reload_state.png`.

## Help card (`WHAT AM I MEANT TO DO?`)

Real tap on `#f12-help-btn` (46×46 at 334,312) in three different missions; card = `#sh-radio-card.sh-on`, label `WHAT AM I MEANT TO DO?`, one line, `Got it` 50 px, card 306×139 at (8,150), `scrollHeight 135 = clientHeight 135`, `#f12-help-btn` display `none` and `#guide-hud` display `none` while the card is up.

| shot | mission | plate | help line |
|---|---|---|---|
| `f12_help_mission1.png` | L1 | `Skate Highway 72 and read the toll seals` / `… — 2880 m` | `Skate Highway 72 — read the toll seals` |
| `f12_help_mission2.png` | M4 `Brothers, working` | `Work the yard — three small jobs` | `Work the yard — three small jobs` |
| `f12_help_mission3.png` | L2 `Checkpoint and notice` | `Face the toll checkpoint at Redrock` / `Read the council notice about the seals — 3006 m` | `Read the council notice about the seals` |

Also observed earlier in the run: E2 → `Ride to the wooded outskirts west of town`. Every line equals the mission's current step; none contains "no goal". While a card is open, the help button is hidden (`display:none`) and a real tap at its old spot does nothing (clean check below).

**Clean check:** with the help card open: `cardOn true`, `helpDisp none`, `guideDisp none`, `teachCount 0`; after closing (real tap on `Got it`): help `flex`, card off. Shots `f12_help_over_card.png`.

## Options (Pause → Options, real taps)

Real taps `#pause-btn` → `#options-btn` → `#f12-options.open` (360×403, `scrollHeight 401 = clientHeight 401`, five rows 56 px, buttons 104×50, `Done` 330×50). Each toggled by real tap:

| option | before → after | screen change measured |
|---|---|---|
| left-handed | `false → true`, body `opt-left` | stick moves bottom-left → bottom-right: `{10,512 110×110}` → `{242,484 138×138}` (with large stick); Go `{316,770}` → `{10,770}`, Use `{328,658}` → `{14,658}`, Swing `{70,658}`, Crouch `{14,604}`, Dodge `{126,716}`, help `{334,312}` → `{10,312}`; overlaps `[]`, out of view `[]`, weapon strip `{336,630}` stays 8 px below the stick |
| stick size | `normal → large` | stick 110×110 → 138×138 |
| haptics | `true → false`, button reads `Off`, body `opt-haptics-off` | `__rswHaptic()` → `false`. No vibration hardware in the cloud browser — state only. |
| reduced motion | `false → true`, body `opt-reduce-motion` | `#rsw-go` `animationName: none`, `transitionDuration: 0s` |
| text size | `normal → large`, body `opt-text-large` | `#sh-goal` 16 px, `#toast` 18 px, `#guide-text` 15 px, `.sh-prompt` 14.5 px |

Shots: `f12_options_panel.png`, `f12_opt_left_handed.png` (panel with `On`), `f12_opt_stick_large.png`, `f12_opt_haptics_off.png`, `f12_opt_reduce_motion.png`, `f12_opt_text_large.png`, `f12_opt_left_handed_live.png` (in-world, stick right / orbs left).

**Kept after reload:** `localStorage['rsw.options.v1']` = `{v:1, leftHanded:true, stickSize:"large", haptics:false, reducedMotion:true, textSize:"large"}`; reloaded the page: body already `opt-left opt-stick-large opt-haptics-off opt-reduce-motion opt-text-large` at the title, `options()` returns all five, `Begin · Survival` resumed at the saved state with stick `{242,484 138×138}`, help `{10,312}`, `#rsw-go` animation `none`, `#toast` 18 px. Shot `f12_opt_after_reload.png`. (Options were then reset to defaults through `setOption` so the later highlight shots show the normal layout; saved value is default now.)

## Findings (from this run, not edited here)

1. **Base build panel overlap:** with the build panel open at scrollTop 0, `document.elementFromPoint` at the centre of `#bb-house-barricade` (24,784 164×46) returns `#bb-select-row` — the select row sits over the Barricade button at the bottom of the panel and a real tap there does not build. After scrolling `#bb-scroll` to the bottom (scrollTop 100, button at y 684) the button is on top and hit-testable. This is the pre-existing build panel, not F12 code.
2. The front door barricade was applied through `__rsw.baseHouseBarricade('front_door')` after the tap did not land (finding 1); tier 2 `Mended 160 HP`.
3. First letter shot taken 1.5 s after opening was mid-animation (card cut at the bottom, close button not painted); re-shown with the same content, settled card measured and shot again (`f12_min0_1_letter.png`).
4. The radio card auto-dismisses after a few seconds: reads taken a round trip later showed the help card already closed (`cardOn false`), so the "help button hidden while the card is open" check and the help shots were taken 0.7–0.8 s after the tap. `#sh-radio-dismiss` is the dismiss button (50 px) while the card is on and 0×0 when it is off.

## Not verified

- §1.2 minute 6–8 choice (not reached by this run).
- The radio "…help…" call **card** on screen (only the plate text and mission signal line were captured).
- Tester conditions ("5 of 5 testers", "tester can say") — probe-observed only.
- Haptics vibration (no hardware in the cloud browser; flag + `__rswHaptic()` false measured).
- Heights other than 390×844; a real iPhone (Safari, safe areas, frame rate).
- Audio (silent cloud browser).
- The guide `?` button opening the help card (the `#f12-help-btn` path was tested; the guide `?` was not tapped).

## Fix pass (F12 fix_pass_f12.md)

Two bugs found in the fresh-profile 390×844 re-run and fixed:

1. **Two objective plates on survival phones.** The survival phone CSS forced `#guide-hud` to `display:flex` regardless of `.guide-on`, so the folded guide plate (`SURVIVE UNTIL MORNING | Step 6 of 12 | ?`) sat over the story plate and its `?` took taps. Fixed in `index.html` (rule gated to `.guide-on`, `:not(.guide-on)` hidden, `body.guide-free-roam` hides the flat free-roam story plate) + `web/guided_start.js` (`guide-free-roam` set only when the guide owns the plate). Live: story beat → one plate `Find the boy who looks like Eli | Watch the ridge — someone small is keeping Eli's pace — 527 m` (`f12_fix_one_plate.png`); free roam → one plate `SURVIVE UNTIL MORNING | Step 6 of 12 | ?` (`f12_fix_free_roam_guide.png`).
2. **Build panel: Barricade covered at scrollTop 0** (finding 1 above). Fixed with a portrait-phone panel cap `min(72vh,520px)`; live real tap on `#bb-house-barricade` at (108.5,707) at scrollTop 0 → `Front door barricaded: Makeshift (100 HP)`; all 17 visible panel buttons hit themselves. Shots `f12_fix_build_panel.png`, `f12_fix_build_panel_after_tap.png`.

The fix pass also retook the five §1.2 condition shots at the true 390×844 page viewport (`f12_p10_cond1*.png` … `f12_p10_cond5_*.png`, `f12_p10_e1_card.png`, `f12_p10_e2_card.png`) and exercised the 6–8 clearing choice (see the table row).
