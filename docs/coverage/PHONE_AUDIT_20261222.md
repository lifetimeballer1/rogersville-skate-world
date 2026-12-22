# Phone audit — 2026-12-22 (Wave D touch HUD v3)

Date: 2026-12-22 · Branch: Wave D (ROGE-11), stacked on `fix/swarm-polish-audit`
Scope: the shipped touch HUD (`web/touch_hud.js`), survival HUD
(`web/survival_hud.js`), guided start (`web/guided_start.js`), base build pill
(`web/base_build.js`), story cards (`web/game.js`), and `index.html`.

Method: headless Microsoft Edge (Chromium) on Windows at 390×844, 360×780 and
430×932, DPR 1, iPhone Safari 17 UA, touch emulation (5 points), booting the
real game from the repo. Layout boxes are also checked statically in
`tests/js/touch_hud_v3_test.mjs`; the live run is `tests/js/touch_smoke.mjs`.
**This is not a real iPhone** — frame rate, heat, Safari gestures and the
owner's 1–10 rating still need the device run in
`docs/coverage/SWARM3_20261214_b0phone.md`.

## Verdict

- **Layout passes**: no overlaps among the persistent HUD and touch controls at
  390×844, 360×780 and 430×932; every visible control is hit-testable; all
  visible labels are ≥11 px.
- **Targets pass**: touch orbs are 44–48 px, Go is 64–76 px, the stick is
  110–134 px, Cruise is 60×44, pause is 44×44, and the survival side rail is
  46×46. The free-skate corner rail (photo / time of day / build) keeps its
  44×44 hit box and only dims to 40 % opacity.
- **Mode-adaptive**: car-family hides Ollie (and Crouch/Dodge); Cycle/Reload
  only appear with a firearm and Swing relabels to **Fire**; Cruise latches the
  throttle so one thumb can steer while the other drags the camera.
- **Arrival card no longer covers Go**: it is a top sheet (panel
  12..378 × 56..407 at 390×844) above the Go orb (316..380 × 770..834).
  Tapping Go dismisses the card; the next Go hold drives. The letter sheet also
  closes on a backdrop tap.
- **The five `fun_smoke` HUD/UX findings are fixed**;
  `tests/js/fun_smoke_known_failures.json` is empty.
- **Still open**: the manual-pop 3-contact chord, full control remapping, HUD
  text contrast over the bright 3D scene, the `maximum-scale=1` zoom lock,
  reduced-motion camera damping, and the owner's real-device rating.

## What changed (Wave D)

| Area | Change |
|---|---|
| Survival HUD declutter | Haul bar shows at most 4 chips (key resources first, recently changed resources surface for 12 s) plus a `+N` overflow chip; zero chips hide. The storage line (`Backpack … · Trunk … · Crate … · Light`) is hidden on touch survival so the needs box clears the Radio orb at 360 px. |
| Contextual slice orbs | Primary row: Radio / Swing / Use. Secondary row: Dodge / Sneak (Crouch). Cycle / Reload are hidden unless a firearm is active. Ollie, Crouch and Dodge hide in car-family. |
| Labels and targets | Every visible touch/survival label is ≥11 px (orb labels 11 px, day 11 px, phase 11.5 px, needs 11 px, haul values 13 px). Orbs are 44–48 px; Cruise 60×44; pause 44×44. |
| Arrival / letter cards | Arrival is a top sheet (`padding-top: 56px`, panel `max-height: min(46vh, 440px)`) with a full-screen backdrop that dismisses on tap; the letter sheet closes on backdrop tap too. Radio card `max-height` is 230 px (160 px at ≤380 px). |
| Cruise latch | New `#rsw-cruise` orb (60×44, `aria-pressed`) merges stick gas, Go hold and Cruise into `input.gas`; braking sets `input.brake` (decel/reverse/manual) and cancels Cruise, and Cruise also cancels in build/photo/dialogue/pause/non-play states and when a survival card (`sh-card-on`) opens. Radio opens the letter on click so the opening tap cannot close it. |
| Car-family | `#rsw-touch.rsw-car` hides Ollie, Crouch and Dodge; Go, Walk and Cruise remain. |
| Guide / objective | The guide no longer hides `.sh-objective`; the objective stacks under the guide plate at top 108 px. Home resolves to `turner-1205-white-house` (profile default and legacy migration). |
| Story cards / side rail | Survival HUD z-index raised to 16 above the side rail (z 14); the arrival/letter overlays sit above the rail. |
| Base pill | `#bb-action` moved to bottom 340 px (repair-all 408; short-screen 260/324) so it clears the needs bars. |
| Late Use | `applyMidLateUse()` opens the choice card first (`openLateChoiceCard()`), then advances with `midLateUseChoice(st)`; `run-roadblock` records a witnessed `toll-run` crime. |

## Measured layout at 390×844 (headless, DPR 1)

Rects are `left,top,right,bottom` in CSS px.

### Free skate

| Control | Rect | Size |
|---|---|---|
| Stick | 16,688,150,822 | 134×134 |
| Go | 300,746,376,822 | 76×76 |
| Ollie | 300,660,376,736 | 76×76 |
| Walk | 322,596,376,650 | 54×54 |
| Cruise | 316,542,376,586 | 60×44 |
| Pause | 334,10,378,54 | 44×44 |
| Build (corner rail) | 184,72,224,112 | 44×44 hit box (dimmed) |

Car-family: Ollie is hidden (`display:none`, 0×0); Walk moves to
322,682,376,736 and Cruise to 316,628,376,672; Go stays at 300,746,376,822.

### Survival (skate, no gun)

| Control | Rect | Size |
|---|---|---|
| Stick | 10,512,120,622 | 110×110 |
| Go | 316,770,380,834 | 64×64 |
| Ollie | 328,714,376,762 | 48×48 |
| Walk | 274,716,320,762 | 46×46 |
| Cruise | 316,494,376,538 | 60×44 |
| Use | 328,658,376,706 | 48×48 |
| Swing | 272,658,320,706 | 48×48 |
| Radio | 218,660,264,706 | 46×46 |
| Crouch | 330,600,376,646 | 46×46 |
| Dodge | 278,600,324,646 | 46×46 |
| Cycle / Reload | hidden | 0×0 |

| Panel | Rect | Size |
|---|---|---|
| Haul bar | 8,8,334,42 | 326×34 |
| Guide plate | 8,50,216,103 | 208×53 |
| Objective | 8,108,216,160 | 208×52 |
| Clock | 228,52,382,114 | 154×62 |
| Side rail (build/map/kit) | 334,150..304 | 46×46 each |
| Weapon strip | 10,630,57,676 | 47×46 |
| Needs | 8,680,216,836 | 208×156 (storage line hidden on touch; 111 px of bars) |
| Pause | 338,4,382,48 | 44×44 |

With a pistol out: Cycle 332,548,376,592 (44×44), Reload 278,546,324,592
(46×46), Swing label **Fire**, weapon strip 10,630,102,676 (92×46). No
overlaps; labels ≥11 px.

Arrival card: panel 12,56,378,407; Go 316,770,380,834. The panel clears the Go
orb by 363 px.

### 360×780 and 430×932

The static layout test (`tests/js/touch_hud_v3_test.mjs`) checks every box at
390×844, 360×780 and 430×932. The live probe at 360×780 caught one real overlap
the first static model missed: the Radio orb (188..234 × 596..642) touched the
needs panel (8..202.4 × 616.3..772) by 14×26 px because the storage line made
the panel 156 px tall. Hiding the storage line on touch survival drops the
needs panel to 111 px (top 661 at 360×780), clearing Radio by 19 px; the smoke
now measures both 360×780 and 430×932 with the gun out.

At 360×780: stick 10,448,120,558; Go 286,706,350,770; Ollie 298,650,346,698;
Walk 244,652,290,698; Use 298,594,346,642; Swing 242,594,290,642; Radio
188,596,234,642; Dodge 248,536,294,582; Crouch 300,536,346,582; Cycle
302,484,346,528; Reload 248,482,294,528; needs 8,661,202.4,772; weapon strip
10,566,102,612 (two 44 px slots so "Board" is not clipped); clock 198,52,352,114;
side rail 304,150..304.

At 430×932: stick 10,600,120,710; Go 356,858,420,922; Ollie 368,802,416,850;
Walk 314,804,360,850; Use 368,746,416,794; Swing 312,746,360,794; Radio
258,748,304,794; Dodge 318,688,364,734; Crouch 370,688,416,734; Cycle
372,636,416,680; Reload 318,634,364,680; needs 8,813,216,924; weapon strip
10,718,57,764; clock 268,52,422,114; side rail 374,150..304.

## Tests and evidence

- `tests/js/touch_hud_v3_test.mjs` — static layout boxes at 390×844, 360×780
  and 430×932, target sizes, label floor, contextual orbs, Cruise, arrival
  card, haul helper, guide/objective, pill, late Use (1028 checks).
- `tests/js/touch_smoke.mjs` — headless touch smoke: free skate Go/stick/Ollie/
  Cruise + canvas look-drag, stick-down brake + release, Cruise cancelled by
  build mode, car-family Ollie hidden, survival arrival tap-to-dismiss + Go,
  Cruise cancelled by the survival letter (and stays off after dismissal),
  contextual orbs, gun Cycle/Reload/Fire, no overlaps, labels ≥11 px,
  hit-testing at 390×844, 360×780 and 430×932. Last run: **45/45 checks
  passed**, 0 page errors, 0 console errors.
- `tests/test_touch_hud_v3.py` and `tests/test_touch_smoke.py` — pytest
  wrappers; the smoke skips when no Chromium/Edge is installed (or
  `RSW_SKIP_TOUCH_SMOKE=1`).
- `tests/js/fun_smoke_test.mjs` — 6/6 pass; `known_failing` is empty.
- Evidence: `docs/evidence/touch_hud_v3/` (before/after 390×844 screenshots,
  360/430 layouts, smoke and probe JSON).
- Full `python -m pytest tests -q`: **197 passed, 1 skipped** (the touch smoke
  runs inside pytest when a Chromium/Edge is installed; 610 s on the slow
  Windows device, much faster on CI).

## Still open

- **Manual-pop / wheelie-pop** still needs Brake/Go + trim + Ollie (3 contacts)
  on a 2-thumb grip; the Dec 14 controls audit's chord finding stands.
- **Full remapping** and pad layout options (left/right swap, auto-roll
  alternatives) are not built; Cruise is the one-thumb throttle latch.
- **Contrast over the 3D scene**: HUD text still sits on the scene with a
  text-shadow; the Dec 14 contrast finding stands.
- **Zoom lock**: the viewport still sets `maximum-scale=1, user-scalable=no`.
- **Reduced motion**: CSS transitions are covered, but camera drag damping is
  not.
- **Real device**: frame rate, heat, Safari touch behaviour and the owner's
  1–10 rating need the iPhone run.
