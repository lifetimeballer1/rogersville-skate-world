# F13 fix pass — phone UI (branch `f13-phone-ui`)

Four findings from the browser run (`playtest_f13.md`) fixed at the root and
re-checked live at 390×844 and 360×780 (coarse-pointer probe, fresh profile,
real Use + card taps). Probe deleted, port 3019 server stopped.

## 1. Corner glyphs, Pause and the clock under a card

`#noir-btn`, `#gb-btn`, `#pause-btn` and `#rsw-survival-hud .sh-clock` were not
in the card-open hide list (`web/f13_phone_ui.js` `MODAL_HIDE`), so they stayed
visible and the first card button sat over `gb-btn`. All four are now in
`MODAL_HIDE` (one rule: `body.card-open … { display: none !important; }`).

Live, resolve card with 5 buttons (390×844): card 8,56 374×349, body scroll
60 = 60, buttons 50 px ×5, every button hit-tests itself;
`noir-btn`/`gb-btn`/`pause-btn`/`sh-clock`/weapon strip/Map/Kit/Build/help/touch
all `display:none`; `__rsw.layoutAudit()` → `checked 5, overlaps [], ok true`.
Shot `f13_fix_card_modal.png`.

## 2. Free-roam guide plate behind the ending card

`index.html` `body.survival-mode #guide-hud.guide-on … display:flex !important`
outranked `body.card-open #guide-hud`. The F13 injected CSS now carries a rule
with one more class, placed after the modal rule:
`body.survival-mode.card-open #guide-hud.guide-on` and
`body.survival-mode.card-open #rsw-survival-hud .sh-objective.sh-on`
(post-card state: `guide-on`, `guide-active`, `guide-free-roam`) → `none`.

Live ending card `THE HORNS COME DOWN` in the guide-free-roam state:
- 390×844: guide plate `display:none` (was visible), objective `none`, card
  8,150 374×567 bottom 717, `scrollHeight 563 = clientHeight 563`, dismiss
  52 px, strip/clock/pause/glyphs `none`, audit `checked 1, overlaps [], ok true`.
  Shot `f13_fix_ending_free_roam.png`.
- 360×780: guide plate `display:none`, card 8,150 344×567 bottom 717,
  `563 = 563`, audit `ok true`. Shot `f13_fix_ending_free_roam_360.png`.

## 3. Claim pill over the stick

The pill was centred (`left:50%`, width shrink-to-fit 195) and its bottom
(252) sat over the stick top (512). First attempt (anchored right, no width
cap) let it shrink-to-fit to 339 px wide and run back over the stick — caught
by the live re-check. Final rule (`@media (max-width:520px) and (min-height:700px)`):
`body #bb-action` goes to the corner opposite the stick with `max-width:196px`
(right 8 in the default layout, left 8 under `.opt-left`), same bottom 252.

| Size | Layout | Pill (x, y, w×h) | Stick (x, y) | Audit |
|---|---|---|---|---|
| 390×844 | default | 186, 518, 196×74 | 10, 512 | 15 checked, overlaps [], ok |
| 390×844 | left-handed | 8, 518, 196×74 | 270, 512 | 15 checked, overlaps [], ok |
| 360×780 | default | 156, 454, 196×74 | 10, 448 | 15 checked, overlaps [], ok |
| 360×780 | left-handed | 8, 454, 196×74 | 240, 448 | 15 checked, overlaps [], ok |

Shots `f13_fix_claim_pill.png`, `f13_fix_claim_pill_360.png`.

## 4. Occlusion-aware audit

`f13LayoutAuditNow` (`web/game.js`) now hit-tests each target's centre with
`document.elementFromPoint`. A target whose centre hits a non-target surface
(sheet body / text) or a target in a higher z-layer (`f13LayerOf`, the highest
z-index on positioned ancestors) is listed in `occluded` and is not audited —
it is unreachable and the top layer takes the tap. Two overlapping targets in
the same layer stay in the list, so two buttons on top of each other still fail
(`reachableTargets` in `web/f13_phone_ui.js`, pure, covered by tests).

| State | 390×844 | 360×780 |
|---|---|---|
| day HUD | 14 checked, ok | 14 checked, ok |
| Pause | 15 checked, occluded noir/gb, ok | 15 checked, occluded noir/gb, ok |
| Options | 6 checked, 17 occluded, ok | 6 checked, 17 occluded, ok |
| Map | 17 checked, 14 occluded, ok | 17 checked, 15 occluded, ok |
| Kit | 1 checked, ok | 1 checked, ok |
| card (resolve) | 5 checked, ok | 5 checked, ok |
| ending (free roam) | 1 checked, ok | 1 checked, ok |

All: `overlaps: []`.

Note: before the Claim-pill fix the audit still flagged the pill over the stick
(hit-test at the stick centre returned the stick, both targets kept → pairwise
overlap). It only skips what a modal layer truly covers.

## Checks

pytest 201 passed, 1 skipped; smoke 62 checks, 0 failed; `--selftest` OK;
f13 373 checks; f12 243; f11 217; f10 543; f9 697; f8 199; f7 100; story
slices 1–5 139 / 419 / 385 / 328 / 475. Known-failure list empty.
