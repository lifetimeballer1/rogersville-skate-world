# fun_audit — phone playtest rig and the F0 truth baseline

This folder holds the evidence for `docs/design/GAME_FUN_PLAN.md` (§2.2
findings) and the tools a stranger needs to re-run it:

| File | What it is |
|---|---|
| `phone_wrapper.html` | A 390×844 iframe on `/index.html`. Open it through the local server so the iframe is same-origin. |
| `playtest_template.md` | Blank playtest record to copy for each milestone (F1, F3, …). Fill every row, attach screenshots. |
| `live_pages.json` | The last recorded GitHub Pages run: URL, SHA, date, how it was read. |
| `live_*.png`, `phone_*.png` | The screenshots cited in the plan (index at the bottom of this file). |

The smoke checks live in `tests/js/fun_smoke_test.mjs` (runner) with
`tests/js/fun_smoke_known_failures.json` (baseline) and `tests/test_fun_smoke.py`
(pytest wrapper).

## 1. Run the smoke suite

This repo has no `package.json` and no `npm test`. The repo test runner is
`pytest` (`pyproject.toml`: `testpaths = ["tests"]`), and it runs the Node
checks through `tests/test_fun_smoke.py`.

```
node tests/js/fun_smoke_test.mjs              # real build; exit 1 while a regression is live
node tests/js/fun_smoke_test.mjs --selftest   # same checks on fixed fixtures; must exit 0
python -m pytest tests/test_fun_smoke.py -q   # both of the above, 2 tests
```

Runtime: about 0.1 s for the Node suite, 0.3 s for the two pytest tests.

The script prints one line per check (`PASS`, `PASS*`, `FAIL`, `ERROR`) and a
summary, and starts with the live Pages record:

```
[FAIL ] guide-home-target (finding 1, behaviour): guide step "home" targets lee-st-house at 2196,-2446 ...
[PASS*] toast-clipped (finding 10, css-box-estimate): CANNOT SEE the clipped toast ...
```

- `ERROR` means the check could not read the shipped source it guards. It is
  never a pass; fix the check.
- `PASS*` means the box math runs but does not reproduce the bug in the
  screenshot. The finding stays open (see the table).

### The six checks

> **F1 update (2026-12-22).** The table's *Today* column is the F0 record. After
> F1: `guide-home-target`, `objective-hidden-by-guide`, `side-buttons-over-cards`
> and `pill-over-needs` print `PASS`; `toast-clipped` prints `PASS` (the phone
> `#toast` now clears by 42 % and the rendered box is measured in
> `docs/evidence/fun_f1/playtest_state.json`). Only `late-use-no-choice` still
> fails. `side-buttons-over-cards` now reads the
> `#rsw-survival-hud.sh-card-on { z-index: 70 }` rule as the HUD's z while a
> modal card is open; `pill-over-needs` reads the new `#bb-action` bottom 252.

| Check id | Plan finding | Kind | What it reads | Today |
|---|---|---|---|---|
| `guide-home-target` | #1 guide sends the player 3.4 km to Lee St | behaviour: runs the real `createGuidedStart()` headless with stub DOM/THREE and the real `data/game/base_sites.json`, with the profile default site `lee-st-house` (as `survival_save.js` defaultProfile hands it in) | expects step "home" to target `turner-1205-white-house` at HOME_SITE (154, −683) | FAIL: targets `lee-st-house` (2196, −2446), 2830 m straight line, plate "Step 3 of 12 · 2.8 km" |
| `objective-hidden-by-guide` | #2 story objective hidden while a story stage is active | CSS guard over `web/guided_start.js`, `index.html`, `web/survival_hud.js` | no rule may hide `.sh-objective` while `body.guide-active` is set | FAIL: `guided_start.js` ships `body.guide-active #rsw-survival-hud .sh-objective{display:none !important;}` |
| `side-buttons-over-cards` | #6 build/map/kit over story cards | CSS boxes at 390×844 from declared values | side rail right 10, 46×46, tops 150/204/258, z 7 (Build, `cornerButton`) and 14 (Map/Kit inline); arrival/letter overlays are inset 0 inside the HUD stacking context (z 7); card z 5/6; `#npc-dialogue` top 160, width min(560px, 92vw), max-height min(48vh, 400px), z 60 | FAIL: arrival and letter overlap all three buttons and stack under them (Build is an equal z tie and paints later in the body; visible on top in `phone_letter_390x844.png`). Dialogue card does not fail: z 60 is above the rail |
| `pill-over-needs` | #9 "Move base here" pill over the health bar | CSS boxes at 390×844 | `#bb-action` bottom 204, min-height 52, 16 px bold, padding 22; pointer-fine `.sh-needs` left 8, width min(54vw, 208), bottom 128, 4 rows × 24 + 3 gaps × 5 | FAIL: pill x 116..274, y 588..640 covers the health + stamina rows of the needs stack (y 605..716) |
| `late-use-no-choice` | #3 late arc consumes a Use with no choice | source guard on `applyMidLateUse()` in `web/game.js` + module probe on `web/mid_late_arcs.js` | no literal late action (`pay-toll`, `run-roadblock`, `pike-play-along`, `tell-families`, `read-notice`, `read-bounty`, …), no `{ anywhere: true }` without a late choice opener | FAIL: 4 literal actions, `anywhere: true`, no choice opener; probe: `advanceMidLateStory({anywhere:true, action:'pike-play-along'})` moves pike → bounty |
| `toast-clipped` | #10 toast clipped left ("ound 2 cloth") | CSS box + approximate Georgia-bold metric | `body.survival-mode #toast` max-width min(56vw, 224px), padding 14, 17 px; line "Found 2 cloth · Common" | **PASS\* — cannot see the bug.** Estimate 189 px against a 190.4 px content box (1.4 px margin). A CSS box check cannot confirm or rule out the clip; it needs a rendered text measurement in a browser |

Why some checks are guards and not playtests: the browser-only code
(`applyMidLateUse`, the HUD CSS, the modal overlays) lives inside
`web/game.js` / `index.html`, which need a real DOM and WebGL. Node here has
no browser binary. So checks 2, 3, 4, 5 read the shipped CSS/source and
compute the geometry the page declares; check 1 and the module half of check 6
run the real modules. The rendered-browser proof for each fix is the playtest
record + phone screenshots required by the plan.

### Known-failures baseline

`tests/js/fun_smoke_known_failures.json` lists the checks that still fail on
today's build (after F1: only `late-use-no-choice`). `tests/test_fun_smoke.py` asserts that the live run fails
**exactly** that list:

- a new failure (or an `ERROR`) fails pytest;
- a live run passes everything in the list → pytest fails with "fixed now,
  remove from fun_smoke_known_failures.json", so the baseline can only shrink;
- never add an id to the baseline to hide a new failure.

`--selftest` proves the checks are not permanently red: it feeds each check a
patched copy of the shipped source that represents the fix (1205 as the house
in the profile, the hiding rule removed, the HUD raised above the rail, the pill
moved up, late actions replaced by a choice opener) and requires all six to
pass.

## 2. Record the live Pages SHA

`docs/evidence/fun_audit/live_pages.json` holds the last checked GitHub Pages
deployment. Every smoke run prints it on line 2. It is read from the Actions
API (no token needed for this public repo):

```
curl -s "https://api.github.com/repos/lifetimeballer1/rogersville-skate-world/actions/runs?per_page=5&branch=feat/rogersville-skate-world" \
  | grep -E '"name"|"head_sha"|"conclusion"|"created_at"'
```

Take the newest "Deploy test build to GitHub Pages" run with conclusion
`success` and update `sha`, `checked`, `run` in the JSON file. Last record
(2026-12-22): live SHA `802f59b73ff13c4222c1307d6b072cd7d9289a8b`, the same as
the audited tree.

## 3. Re-run the phone audit

1. From the repo root: `python3 -m http.server 3019 --bind 0.0.0.0`.
2. Open `docs/evidence/fun_audit/phone_wrapper.html` in the browser panel or a
   browser session. Open it through the preview/session URL (the wrapper is an
   iframe on `/index.html`, so it needs the same origin).
3. Touch the game inside the iframe:
   `const w = document.getElementById('frame').contentWindow; const r = w.__rsw;`
   Click `#load-screen` when its class is `ready` to leave the title.
4. Debug hooks used in the F0 audit: `r.debugSlice.teleport(x, y)`,
   `r.debugSlice.setStory(...)` / `setMidLate(...)`, `r.earlyStoryAction(...)`,
   `r.pressUse()`, `r.survivalUseAction()`, `r.closeStoryCards()`,
   `r.survival.weapons.pickupList()` (reload the page after each step when the
   state gets tangled).
5. Take the screenshot, read the state back, and write both into a copy of
   `playtest_template.md`.

Known limits, true for every record produced this way:

- **Hooks, not natural play.** The cloud browser runs at about 2 fps
  (software GL), so riding, unassisted fights, a full day and a night raid are
  not practical there. A record driven by hooks must say `[RUN·hook]`.
- **No touch HUD.** The wrapper is a mouse-pointer page and the touch HUD
  mounts only on `(pointer: coarse)` (`web/touch_hud.js`). The orbs and stick
  do not appear in wrapper screenshots. Touch layout needs a real phone or a
  coarse-pointer emulator.
- **Fine pointer rule.** On a fine pointer, `.sh-needs` sits at bottom 128 px
  (`index.html`), which is the layout the pill check computes.
- **Rows that need a real device** (frame rate, heat, Safari, touch targets)
  stay open until checked on an iPhone.

## 4. Screenshot index

Live GitHub Pages (desktop viewport): `live_title_desktop.png`,
`live_after_begin.png`, `live_arrival_card.png`, `live_letter.png`.
Local HEAD `802f59b7`, 390×844 wrapper: `phone_title_390x844.png`,
`phone_arrival_390x844.png`, `phone_arrival_top_390x844.png`,
`phone_arrival_bottom_390x844.png`, `phone_letter_390x844.png`,
`phone_help_card_390x844.png`, `phone_step2_cache_390x844.png`,
`phone_hunter_dialogue_390x844.png`, `phone_watcher_week_390x844.png`,
`phone_nathan_dialogue_390x844.png`, `phone_street_fight_390x844.png`,
`phone_council_dialogue_390x844.png`, `phone_sam_choice_390x844.png`,
`phone_shepherd_search_390x844.png`, `phone_death_day3_hazard_390x844.png`,
`phone_after_wake_base_390x844.png`.

Other evidence folders `docs/evidence/story_slice1..4/` are 2D logic drawings
of HUD cards and story state, not game renders; each page is now marked as
such.

## 5. When a check is fixed

1. Fix the behaviour in code (F1 first: guide target and the objective plate).
2. Run `node tests/js/fun_smoke_test.mjs`; the check now prints `PASS`.
3. Remove its id from `tests/js/fun_smoke_known_failures.json` in the same PR.
4. Run `node tests/js/fun_smoke_test.mjs --selftest` and
   `python -m pytest tests/test_fun_smoke.py -q`.
5. Add the browser playtest record (copy of `playtest_template.md`) and phone
   screenshots under `docs/evidence/fun_<milestone>/`, and update the finding
   in `docs/design/GAME_FUN_PLAN.md`.
