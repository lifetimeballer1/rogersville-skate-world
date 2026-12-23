# F12 fix pass — one plate at 390×844, build panel tappable, §1.2 minute 6–8

Branch `f12-tutorial` (working tree, uncommitted). Probe: `_f12_probe/` (390×844 iframe of a patched `index.html` copy, coarse-pointer shim), fresh profile, page viewport set to 390×844 so real `page.mouse` taps reach every y, CDP `Page.captureScreenshot` clip 390×844, load screen dismissed and gone before every shot.

## 1. Two objective plates on survival phones (root cause + fix)

**Found in the fresh-profile run.** The survival phone CSS in `index.html` read:

```
body.survival-mode #guide-hud, body.survival-mode #rsw-survival-hud .sh-objective { ... display:flex ... }
```

That forced `#guide-hud` to `display:flex` in survival mode regardless of its class. F12 folds the guide by removing `.guide-on` (`#guide-hud{display:none}` in `guided_start.js`), but the survival rule overrode it — so the folded guide plate (`SURVIVE UNTIL MORNING | Step 6 of 12 | ?`) sat on top of the story plate and its `?` button took taps at (180,70). Measured before the fix, mid mission (E4): `#guide-hud` class `""`, computed `display:flex`, rect `8,50 208×52`, z 8; `#sh-objective.sh-on` `display:flex`, rect `8,50 208×84`; `document.elementFromPoint(180,70)` → `#guide-help` inside the guide. Shot `f12_p10_cond3_plate.png` (pre-fix): `SURVIVE UNT… | Step 6 of 12 | … west of town — 399 m`.

**Fix (index.html + web/guided_start.js + fold check):**
- survival rule now `body.survival-mode #guide-hud.guide-on, body.survival-mode #rsw-survival-hud .sh-objective { … }`;
- `body.survival-mode #guide-hud:not(.guide-on){display:none}` — the folded guide is hidden;
- free roam: `guided_start.js` sets `body.guide-free-roam` only when the guide owns the plate (`own`), and `body.survival-mode.guide-free-roam #rsw-survival-hud .sh-objective{display:none !important}` stands the flat "Free roam" story plate down. The class is `guide-free-roam`, not `guide-active`, so story beats keep their plate (the existing `objective-hidden-by-guide` audit check stays green: `body.guide-active` alone never hides `.sh-objective`).

**Live re-check (390×844, same probe):**
| state | body class | `#guide-hud` | `#sh-objective` | shot |
|---|---|---|---|---|
| story beat (mid M1 mission, after `stageLate('none') stageMid('none')`) | `… survival-mode` | class `""`, `display:none`, 0×0 | `sh-on`, `display:flex`, `Find the boy who looks like Eli \| Watch the ridge — someone small is keeping Eli's pace — 527 m` | `f12_fix_one_plate.png` |
| free roam after the story (`late-done`, guide step 6 of 12) | `… survival-mode guide-active guide-free-roam` | `guide-on`, `display:flex`, `SURVIVE UNTIL MORNING \| Step 6 of 12 \| ?` | `sh-on`, `display:none` | `f12_fix_free_roam_guide.png` |
| story beat (E4 clearing, hunter stage) | `… survival-mode` | `display:none` | `sh-on`, `display:flex`, `Set your own trap at the bait radio \| Hide nearby and wait for the hunter — 527 m` | (`f12_p10_cond4_choice_prompt.png` is pre-fix; the plate is measured above) |

## 2. Base build panel: Barricade covered at scrollTop 0 (root cause + fix)

**Found in the fresh-profile run (§1.2 minute 8–10).** With the build panel open on the House tab at 390×844: `#bb-panel` was capped at `min(60vh,400px)` = 400 px, `#bb-scroll` viewport 323 px against 423 px House-tab content. `#bb-house` therefore sat at y 716..837 and its actions row (`#bb-house-barricade` 24,784 164×46) was clipped under the sibling `#bb-controls` row: `elementFromPoint` at the Barricade centre returned `#bb-select-row` and a real tap did not build.

**Fix (`web/base_build.js` STYLE):** portrait-phone rule

```
@media (max-width:520px) and (min-height:700px){ #bb-panel{max-height:min(72vh,520px)} }
```

390×844: cap 520 px, panel 378×500 at y 336..836, `#bb-scroll` 356×423 = content 423, no scroll; House tab: tabs 517..563, tiles 569..693, House openings 616..737 (pre-fix 716..837), actions 684..730, controls 779..825.

**Live re-check, real `page.mouse` taps:**
- all 17 visible panel buttons hit themselves at scrollTop 0 (`hitSelf:true` for every one, including `bb-house-barricade` 24,684 169×46 → top `bb-house-barricade`); before: `bb-house-barricade` top `bb-select-row`, `bb-house-door` top `bb-remove`;
- fresh profile: real tap `Claim this lot` (195,555) → claimed + build panel opened (House tab, scrollTop 0) → real tap Barricade at its centre (108.5,707) → `front_door` tier 0 → 1, 100/100, toast `Front door barricaded: Makeshift (100 HP)`, button reads `Upgrade`. Shots `f12_fix_build_panel.png` (panel, before tap), `f12_fix_build_panel_after_tap.png` (= `f12_p10_cond5_built.png`), `f12_p10_cond5_build_panel.png`.

## 3. §1.2 minute 6–8 — now exercised

Fresh profile, real taps only (player position via `setPlayerPos` as the walking stand-in): Begin · Survival → arrival card (`Read Ruth's letter` / `Ride on`, 52 px) → letter (`Back to the road` 52 px) → board step (guide step 1 `Find a loot spot`, folded under the story plate) → real tap Use orb at the First cache (30.6,−643.2): `TAP USE · Search the First cache · QUIET 10 m · find metal, wood, cloth` → toast `Found 1 fuel · Uncommon`, haul `HAUL 1 · AT RISK 1`, clock `06:15 DAY 1 Dawn`, plate `Ride to the white house at 1205` → at 1205 real tap `Claim this lot` → real tap Barricade → `Front door barricaded: Makeshift (100 HP)`. Mission cards `E1 · COMPLETE 1205 is yours … NEXT · E2 Find the voice on the radio` (buttons 161×52), continue → plate `Find the voice on the radio \| Ride to the wooded outskirts west of town — 399 m` → at the clearing (420,−980): `E2 · COMPLETE`, `E3 · COMPLETE The voice is bait` cards; stage `trap`, plate `Set your own trap at the bait radio \| Use the bait radio to set your snare — 0 m`, edge watcher `{visible:true, turning:false}`, hide spot visible; real tap Use → `SHEPHERDS' SIGN` radio card (306×253, no scroll, `Got it` 50 px) → real tap Use at the bait radio → `BAIT RADIO · NOTE` card; **real tap on `Set your trap`** (Use orb at 352,682) → stage `hunter-coming`, line `Hide spot marked in sage. Stay out of his light.`, plate `Set your own trap at the bait radio \| Hide nearby and wait for the hunter — 0 m`.

**Mark for 6–8: PASS (probe-observed) for the "fight or slip past" half; the plan's "loot a second, louder cache, or turn back" half is NOT in this build's first 10 minutes.** Measured: `lootDirector().listPlaces()` around spawn→1205 shows every place is risk 1 (`QUIET`, r 10): containers at (127,−714), (128,−678), (13,−635), shed at (146,−708); the nearest risk ≥ 2 place is 1531 m away (store roof, VERY LOUD). So a tester at minute 6–8 is offered the clearing choice (read the sign / note quietly while the watcher stands, or set the trap: the watcher turns only when loud — `speed > 6` or a swing within 2.5 s inside 10 m) and the "turn back" is simply not going to the clearing. The louder second cache in §1.2 is an open content gap, not fixed in this pass (it needs a LOUD place placed on the 1295→1205 route, which is a design/data change). Shots: `f12_p10_cond4_clearing.png`, `f12_p10_cond4_read_sign.png`, `f12_p10_cond4_read_note.png`, `f12_p10_cond4_choice_prompt.png`, `f12_p10_cond4_trap_set.png`.

## 4. §1.2 marks (fresh-profile run, full 390×844 viewport)

| Minute | Mark | Evidence |
|---|---|---|
| 0–1 | PASS (probe-observed) | arrival card `DAY 1 · THE QUIET` (Read Ruth's letter 52 px / Ride on 52 px); letter `Ruth Bell's letter — for Nathan`, `Back to the road` 330×52; board step → guide step 1, plate `Find a loot spot`; stick taught naturally. `f12_p10_cond1.png`, `f12_p10_cond1_letter.png`, `f12_p10_cond1_board.png` |
| 1–3 | PASS (probe-observed) | prompt `TAP USE · Search the First cache · QUIET 10 m · find metal, wood, cloth`; real tap Use → `Found 1 fuel · Uncommon`, `HAUL 1 · AT RISK 1`, clock `06:15 DAY 1 Dawn`, plate `Ride to the white house at 1205`. `f12_p10_cond2_cache_prompt.png`, `f12_p10_cond2_cache.png` |
| 3–6 | PASS (probe-observed) | plate `Find the voice on the radio \| Ride to the wooded outskirts west of town — 399 m`; mission E2 signal `Bag radio · static …help… · wooded outskirts west of town`; radio call card `BAG RADIO · STATIC …help…` exists (read via `#sh-radio-card`, not captured on screen). `f12_p10_cond3_plate.png` |
| 6–8 | PASS (probe-observed) — one half | clearing choice above; "louder second cache" absent (measured). `f12_p10_cond4_*.png` |
| 8–10 | PASS (probe-observed) | real tap `Claim this lot` → build panel → real tap Barricade → `Front door barricaded: Makeshift (100 HP)`; E1 card `1205 is yours … NEXT · E2`; next plate `Find the voice on the radio — 399 m`. `f12_p10_cond5_build_panel.png`, `f12_p10_cond5_built.png`, `f12_p10_e1_card.png` |

Tester conditions (5 of 5 testers…, 4 of 5 can state the next step) cannot be measured by the probe. Shots `f12_p10_cond2..cond5` were taken in the fresh run before the one-plate CSS fix (they still show the old guide title over the story plate at top-left); the fixed plate is `f12_fix_one_plate.png` / `f12_fix_free_roam_guide.png`.

## 5. Tests added for the fix

- smoke `f12-one-objective-line`: survival guide rule gated to `.guide-on`, `:not(.guide-on)` hidden, `guide-free-roam` stands the free-roam story plate down, the unconditional `body.survival-mode #guide-hud,` selector is gone.
- `tests/js/f12_tutorial_test.mjs` block 7: the same CSS assertions + `guide-active` never hides `.sh-objective`; build panel portrait rule, 520 px cap ≥ 500, 445 px viewport ≥ 423 px House-tab content, panel on screen, house box in the scroll body, controls row sibling.

## Not re-run live

- The options / help-card / teach-once steps of the earlier playtest (unchanged by this pass).
- A second fresh profile for a clean 0–1 shot after the CSS fix (the fixed story/mid plate is `f12_fix_one_plate.png`).
- Haptics vibration (no hardware), audio (silent cloud browser), real iPhone.
