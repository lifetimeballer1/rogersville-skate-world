# QA log — third agent (QA + docs lane)

No game code, models, assets, or shared files are edited here. Each loop: pull base, review open PRs, run existing tests, check the guided route, log findings.

> **Historical note (added 2026-12-22, F0).** Loops 1–12 below are dated 2026-12-16 and describe heads up to `a4cc444`, before story slices 1–5 and atmosphere S1–S8. Their "passed" numbers are pytest counts of that day, not play evidence. Their route notes, including the Lee St base default, are stale. For the current state read **Loop 13** and `docs/design/GAME_FUN_PLAN.md` §2 (every claim has a `file:line` or a screenshot under `docs/evidence/fun_audit/`), and run `tests/js/fun_smoke_test.mjs`.
> `docs/evidence/story_slice1..4/` are 2D logic drawings of HUD cards and story state, not game renders (each page is marked; slice 1 has a README).

## Loop 1 — 2026-12-16

Head: `4746073` (`474607374775c34b374a53e37195ccbd87775d3e`, `origin/feat/rogersville-skate-world`)
| PRs checked: 1 | Tests: 58 passed, 1 skipped (0 failed) | Route: issues at first loot / base centre (see below) | Overlaps: PR #5 touches shared `web/game.js` (Muse lane) | Top issue: default base site sits in hazards

### Open PRs checked

- **PR #5** — `layout-ground-authority` -> `feat/rogersville-skate-world`
  ("Town layout slice 1+2: one ground authority with reseat, layout audit gates"), +230/-13, 4 files:
  - `tools/layout_audit.py` (new, 76 lines) — web/+tools lane
  - `web/game.js` (modified, shared single-writer file) — Muse lane
  - `web/ground_authority.js` (new, 87 lines) — pure ground cascade module (mesh > grid > DEM, upgrades only, reseat dependents)
  - `web/ground_authority_test.html` (new, 31 lines) — self-check page
  - Lane check: no `assets/` or `models/` changes (model-agent lane untouched). Only shared-file risk is `web/game.js`; PR #5 is the only open PR right now, so no second-agent conflict, but it must remain the only PR touching `web/game.js` until merged.
  - Read-through notes: reseat callback chains `base.refreshModels`, `survival.loot.refreshGround`, player, parked cars, signs; `sampler.sample` returning NaN falls through to grid -> DEM -> 0. `layout_audit.py` is read-only JSON scoring with `--fail-on-regression`.
  - PR body says it still **needs a phone ride spawn->base at dawn/night before merge**; not merged here (QA lane does not merge).
  - Not tested on PR branch head (base-only test run, existing tests only).

### Existing tests (base `4746073`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 2.46s.
  - Skipped: `tests/test_skate_kit.py:62` — "kenney_suburban pack is not extracted" (fixture not present; not a failure).
- `node --check` on copied `web/game.js` -> OK.
- No failures.

### Guided route check (browser, local server from clean worktree, 800x482 viewport)

Played in a fresh profile (no save): title -> `Begin - Survival` -> guide `rsw.guide.v1` created (`owns:true`, step 0).

1. **Spawn** `(1500, -2405)` — "Grab your board", Step 1 of 6, 3 m. HUD clean at spawn; no overlap between day/time plate, resource bar, guide panel, needs panel and touch pads. Ground seat matches terrain mesh sampler (`z = meshZ = -18.24`).
2. **Step 2** after stepping to the board target: "Find a loot spot" / `Step 2 of 6 · 253 m`, target loot node #55 at `(1682.9, -2230.3)`. **First loot is 253 m from spawn** (known blocker target <50 m is still live). The first guide target is not a nearby loot node; nearest loot node from spawn is #55 at 252.9 m and all six nearest are >250 m.
3. **At first loot node** `(1682.9, -2230.3)` — `Search the wreck` prompt appears and "Find a loot spot / Step 2 of 6 · Here". Ground seat matches mesh (`-21.69`). **HUD overlap:** the in-world `[E]USE · Search the wreck` prompt renders through/over the guide panel line at this viewport. The fields around the wreck are pale/washed-out green-brown (pale fields blocker still visible).
4. **Default / active base lot** — `window.__rsw.base.getSite()` reports `us72-strip-placeholder` ("**US-72 strip placeholder site**"), centre `(2180, -2650)`. Teleporting there triggers `Hazard: -10 health` (health 100 -> 90) from risk-map hazards `h_strip_1` fire r10 and `h_strip_2` noise r12 at the site centre, and the view sits inside dark structure geometry with a pale flat slab underfoot (Build base button visible). **Hazard at base centre confirmed.** The surveyed alternative `survey-downtown-edge` centre `(2306, -2572)` is inside `h_ledger_1` fire r8; `survey-us72-strip-east` `(2232, -2482)` had no hazard at its centre.
5. **Brief coords `(2196, -2446)`** ("boarded cream house base") — no base site at those coordinates in `data/game/base_sites.json` at this head (nearest listed site is the placeholder at 2180,-2650). Probe at `(2196,-2446)` had no hazard and ground `z = meshZ = -9.23`. The brief's base-lot coordinate appears stale relative to head `4746073`.
6. **Needs drain** — code at head: hunger `-0.12/s`, thirst `-0.18/s` on wall-clock time (`clockDt`); observed over ~67 s wall time: hunger 80 -> 72, thirst 80 -> 67. Full bar lasts ~11 min (hunger) / ~7.4 min (thirst) at these rates; day 1 length is 240 s. At zero, health drains 1.2/s.
7. **Sinking/floating** — `setPlayerPos` ground-seat vs `terrainHeight.sample` delta was `0.00 m` at spawn, loot node, placeholder lot, downtown survey site and `(2196,-2446)` on this base (before PR #5). No floating/sunk visual observed at the spawn or loot screenshot.
8. **Not verified this loop:** riding the route with real steering/touch input across 253 m (movement was teleport probes only; headless tab timing makes a long ridden run impractical here), collision/invisible-wall walkthrough, portrait 390x844 phone layout, PR #5 branch behavior after merge.

### Top 3 issues (ranked)

1. **Default base site is inside hazards and structure geometry** — `us72-strip-placeholder` centre `(2180,-2650)`: `Hazard: -10 health` on entry (fire r10 + noise r12) and view inside dark mesh slab/building; placeholder site name is also player-facing text in base UI/data.
2. **First guided loot is 253 m from spawn** — node #55 `(1682.9,-2230.3)`, guide shows "Step 2 of 6 · 253 m"; misses the <50 m first-loot target. (Nearest site to that loot is `survey-wheeler-lake-shore`, 34 m away, not the strip lot.)
3. **HUD overlap at the loot spot** — in-world `[E]USE · Search the wreck` prompt collides with the guide panel line at 800x482; also fields render pale/washed out.

### Status / stopping point

Loop 1 complete; no code files changed. QA log committed on branch `qa/third-agent` off `4746073`. `COORDINATION.md` was not present on base at this head. Next loop: re-pull base, re-check open PRs (including PR #5 once merged on the phone), re-run tests and route.

## Loop 2 — 2026-12-16

Head: `e9ae1ac` (`e9ae1acc49fbaa01c45aef399c8a253179c1b71e`, merge of PR #7 "collider slide-along, stuck escape, first loot within 50m")
| PRs checked: 3 open (#5, #8 own, #9) | Tests: 58 passed, 1 skipped (0 failed) | Route: first loot fixed at 14 m; base centre hazard still live | Overlaps: PR #5 + PR #9 both touch `web/game.js`; PR #5 now CONFLICTING | Top issue: base site still hazardous/placeholder pending PR #9

Read `COORDINATION.md` (now present on base): Muse lane owns `web/` + `tools/`; model agent owns `assets/` + house lot `(2196,-2446)`; shared `web/game.js` lock says PR #5 edits are in different regions and whichever merges second rebases.

### Open PRs checked

- **PR #9** — `hazard-needs-clock` -> base, rebased on `e9ae1ac`: Muse lane slice B, +242/-16, 4 files:
  - `web/game.js` (modified, shared single-writer file) — hazard block, needs rates, `clockCredit`, `siteLine`
  - `web/hazard_needs.js` (new, 111 lines, pure module) — `NEED_RATES` (hunger 0.06/s, thirst 0.09/s), `clockCredit`, `pointOnLot`, `hazardSuppressedAtBase`, `createHazardTelegraph`, `hazardWarningLine`
  - `web/hazard_needs_test.html` (new, 80 lines) — self-check page (claims 15 assertions)
  - `data/game/base_sites.json` (1-line name change: "US-72 strip placeholder site" -> "US-72 strip camp")
  - Lane: web/+data only, no `assets/` or `models/`, model lot untouched. **Overlap:** both PR #9 and PR #5 modify `web/game.js` (PR #9 also replaces `riskVisited` with `hazardTelegraph`; no leftover `riskVisited` refs on the PR branch). `COORDINATION.md` says Muse holds `web/game.js`; second-to-merge must rebase.
  - Read-through: hazard telegraph warns first (2500 ms grace, banner + raid-warn sound) then hits only while inside the damage ring; suppresses hazards centred on the active/claimed base lot or while rider is on lot +2 m margin; `hazardsAt` honours `poiId`; `resolveHazard` emits `hazard:hit` as before. `siteLine` drops the "· dev placeholder" suffix; `name` becomes "US-72 strip camp" while the id stays `us72-strip-placeholder`.
  - Risk to check on phone: `clockCredit(rawDt)` credits only 0.05 s for any frame >0.25 s ("load hitch"); a sustained low-fps phone (<4 fps) would also get 0.05 s/frame, slowing day clock and needs versus wall time. Needs halved to 0.06/0.09 (80 hunger ~22 min, 80 thirst ~15 min at 20 fps+).
  - PR body: self-check page 15 assertions; not verified on phone; do not merge without phone check. Not merged here; not run on PR branch head.
- **PR #5** — `layout-ground-authority` (still open): **now `CONFLICTING` / `DIRTY` after PR #7 merged**; needs rebase on `e9ae1ac` before merge. Same 4 files as loop 1, still no model-lane overlap; also overlaps PR #9 in `web/game.js` (different regions per COORDINATION).
- **PR #8** — this QA log (docs-only).

### Existing tests (base `e9ae1ac`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 1.57s (same skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted).
- `node --check` on copied `web/game.js` (`e9ae1ac`) -> OK.
- No failures.

### Guided route re-check (browser, fresh profile, 1000x700 viewport, base `e9ae1ac`)

1. **Spawn** `(1500, -2405)` — guide "Grab your board", Step 1 of 6, 3 m. Ground `z = -17.98`.
2. **Step 2** — guide target is now loot node #11 **"First cache"** at `(1511.7, -2397.4)`: **13.8 m from spawn** (14 m from board), `Step 2 of 6 · 14 m`. First-loot blocker from loop 1 (253 m) is fixed on base by merged PR #7; the nearby cache is labeled "First cache" and prompt reads `TAP USE · Search the First cache`.
3. **At first cache** — screenshot at `(1511.7,-2397.4)`: cache sits on/next to the sidewalk by the road, player seats at `z = -18.27`, no floating/sunk observed; guide panel and the in-world `TAP USE` prompt do **not** overlap here (prompt is lower on screen). The old 253 m "Search the wreck" target is no longer the first guide target.
4. **Default base site** — still `us72-strip-placeholder` ("US-72 strip placeholder site") and teleporting to its centre `(2180,-2650)` still triggers `Hazard: -10 health` (health 100 -> 90) on base: both fixes live only in unmerged PR #9. Guide still says "Find a loot spot · Step 2 of 6 · 714 m" from that point.
5. **Not re-run this loop:** full route riding (still teleport probes), hazard telegraph behavior on PR #9 branch, phone portrait layout.

### Top 3 issues (ranked)

1. **Base-site hazard + placeholder name still live on base** — `us72-strip-placeholder` centre `(2180,-2650)` drains `-10 health` and shows placeholder title; PR #9 addresses both but is unmerged and needs phone check.
2. **PR #5 is now `CONFLICTING` after PR #7 merged** and both PR #5 and PR #9 touch `web/game.js`; rebase PR #5, merge one at a time, rebase the second (COORDINATION).
3. **PR #9 `clockCredit` on low-fps phones** — any frame >0.25 s credits only 0.05 s, so sustained <4 fps jank slows the day clock/needs versus wall time; verify on phone before merge.

### Status / stopping point

Loop 2 complete; no code files changed. QA log updated on `qa/third-agent` (merge commit `5ddbd38` + docs commit), pushed to PR #8. Next loop: re-pull base, check whether PR #9 merged, re-run tests and route checks.

## Loop 3 — 2026-12-16

Head: `e9ae1ac` (unchanged from loop 2 after fresh fetch; PRs #9-#12 opened but none merged)
| PRs checked: 6 open (#5, #9, #10, #11, #12, own #8) | Tests: 58 passed, 1 skipped (0 failed) | Route: unchanged — first cache 13.8 m, base `(2180,-2650)` hazard still live | Overlaps: `web/game.js` touched by 4 open PRs (#5, #9, #10, #11); `tools/layout_audit.py` add/add PR #5 vs #12 | Top issue: four PRs stacked on shared `web/game.js`, PR #5 conflicting/duplicated

Fetched origin before and during the loop (`git fetch origin --prune`). Base stayed `e9ae1ac`; new PR branches #10/#11/#12 appeared. `origin/layout-ground-authority` was updated (`7df588a` -> `79ea307`) and a new branch `layout-ground-authority-2` exists at `e9ae1ac` with no commits yet.

### Open PRs checked (all read-only; none merged/tested on branch head)

| PR | Branch | Files | Lane / overlap | Notes |
|----|--------|-------|----------------|-------|
| #12 | `layout-driveways-signs-cars` | +760: `tools/README_layout_audit.md` (32), `tools/layout_audit.py` (628 new), `tools/test_layout_audit.py` (100) | Tools/Muse only; **add/add collision with PR #5 `tools/layout_audit.py`** (both add that path from base) | Pure stdlib audit: driveways, sign candidates, parked-car candidates; `--check` baselines. Its 5 tests are in `tools/`, outside `tests/` and outside pytest `testpaths`, so `python -m pytest tests -q` will not run them (need explicit path). Not run here (existing tests only). |
| #11 | `risk-map-spatial` | +588/-4: `web/game.js` (+14 closure), `web/risk_map_spatial.js` (416 new), `web/risk_map_spatial_test.html` (64 new), `web/risk_map_ui.js` (+94/-4) | Web/Muse; overlaps `web/game.js` region with #5/#9/#10 | Spatial canvas above list, list fallback kept, base shown only once claimed (`siteClaimedHere()`); no save-shape change. PR body: not played in browser/phone; canvas sizing, tap targets, legibility, 250 ms draw cost unmeasured. No assets touched. |
| #10 | `sound-weather-layers` | +700/-3: `web/game.js` (+48/-3), `web/sound_layers.js` (305 new), `web/weather_systems.js` (231 new), `web/sound_weather_test.html` (116 new) | Web/Muse; overlaps `web/game.js` region with #5/#9/#11 | Procedural WebAudio on master gain (M mutes), old skate-roll chain kept as try/catch fallback; seeded weather from `survivalProfile.seed`; probes `__rsw.weather()`, `__rsw.soundLayers()`. No assets/house files. PR body: claims 18 Node assertions in self-check page only (no standalone Node test file added); actual listening + phone ride not verified — "do not merge without a listen". |
| #9 | `hazard-needs-clock` | +242/-16: `web/game.js`, `web/hazard_needs.js`, `web/hazard_needs_test.html`, `data/game/base_sites.json` (name only) | Web/Muse; overlaps `web/game.js` with #5/#10/#11 | Unchanged from loop 2, still CLEAN/MERGEABLE; phone check pending. |
| #5 | `layout-ground-authority` | +450/-122, 5 files (updated head `79ea307`): `web/game.js` (+247/-122), `tools/layout_audit.py` (76 new), `web/ground_authority.js` (87 new), `web/ground_authority_test.html` (31 new), `COORDINATION.md` (+9) — likely stale merge-base display | Web/Muse; **CONFLICTING**; overlaps `web/game.js` with #9/#10/#11 and `tools/layout_audit.py` add/add with #12 | Updated/rebased branch still reports `CONFLICTING` (mergeState `UNKNOWN` at one check); `COORDINATION.md` shows as added in the PR. If #12 lands, #5 should drop its `layout_audit.py` slice; if #5 lands, #12 must rebase its expanded audit tool. Phone ride still required per body. |
| #8 | `qa/third-agent` | `docs/qa-log.md` only | QA lane; none | This log. |

Lane summary: no open PR touches `assets/` or `models/` (model-agent lane and house lot `(2196,-2446)` untouched by all PRs checked). Every web PR touches shared `web/game.js` — per `COORDINATION.md` Muse holds that file, merge serially and rebase the next PR. PR #12 has no web files and is the only one with zero `web/game.js` overlap.

### Existing tests (base `e9ae1ac`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 7.40s (same skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted). No failures.
- `node --check web/game.js` was OK in loop 2 on the same base commit; base unchanged.

### Guided route

Base is byte-identical to loop 2 (`e9ae1ac`), so the loop 2 route probes stand unrepeated: fresh save -> spawn `(1500,-2405)` -> First cache `(1511.7,-2397.4)` at 13.8 m (`Step 2 of 6 · 14 m`); default base site still `us72-strip-placeholder` at `(2180,-2650)` triggering `Hazard: -10 health`. No merged change affects the route this loop.

### Top 3 issues (ranked)

1. **Four open PRs stack on shared `web/game.js`** (#5, #9, #10, #11), and PR #5 also duplicates PR #12's `tools/layout_audit.py`; PR #5 is CONFLICTING. Merge one at a time and rebase the rest; consider dropping PR #5's audit slice in favor of #12.
2. **Base-site hazard + placeholder name still live on base** (`us72-strip-placeholder`, centre `(2180,-2650)`); PR #9 fixes both but is unmerged pending phone check.
3. **New PRs need device/real-browser QA and some tests are outside CI path** — #10 needs a listen and phone ride; #11 needs browser/phone canvas sizing, tap targets and draw-cost check; #12's tests live in `tools/` and are not collected by the default `pytest tests -q`.

### Status / stopping point

Loop 3 complete; no code files changed. QA log updated on `qa/third-agent` after merging latest `origin/feat/rogersville-skate-world`, pushed to PR #8. Next loop: re-fetch, pull latest base (PRs #9-#12 may merge), re-run tests and route.

## Loop 4 — 2026-12-16

Head: `b8e1b6a` (merge of PR #12 layout audit tool + PR #8 QA loop 1 log; base advanced from `e9ae1ac` during loop 3 push)
| PRs checked: 7 open (#15, #14, #13, #11, #10, #9, #5) | Tests: 58 passed, 1 skipped; new tools test 5 passed | Route: unchanged (runtime files identical to `e9ae1ac`) | Overlaps: #15 supersedes #5/#13 but both duplicates still open; #9/#10/#11/#15 all touch `web/game.js` | Top issue: duplicate PRs #5/#13 still open and `web/game.js` PR stack

Fetched origin; base is `b8e1b6a`. PR #8 (QA loop 1/2 log) is **MERGED**; PR #12 (layout audit tool) is **MERGED**; PR #5's rebased replacement PR #15 opened; PR #14 opened.

### Open PRs checked

| PR | Branch | Files | Lane / overlap | Notes |
|----|--------|-------|----------------|-------|
| #15 | `layout-ground-authority-3` | +160/-21: `web/game.js` (+36/-15), `web/ground_authority.js` (87 new), `web/ground_authority_test.html` (31 new), `COORDINATION.md` (+6/-6) | Web/Muse; CLEAN/MERGEABLE; overlaps `web/game.js` with #9/#10/#11 | PR #5 rebased onto `b8e1b6a`; dropped its duplicate `tools/layout_audit.py` slice so PR #12's audit stays; resolves 3 `web/game.js` hunks keeping collision_slide + ground_authority and mesh/grid reseat; body says #5/#13 closed superseded and #9 rebases after it merges. **#5 and #13 still show OPEN/DIRTY at this check** — owner should close them. Phone ride spawn->base dawn/night still unverified. |
| #14 | `building-classification` | +72: `tools/classify_buildings.py` (new) | Tools/Muse only; CLEAN/MERGEABLE; no overlap with any open PR | Proposes building classes (house/shop/shed/industrial/church/civic/unknown) + facing_deg toward nearest road; proposals only, `overrides.json` stays hand-edited. No test file added; not run on branch head (tools-only, no runtime). |
| #13 | `layout-ground-authority-2` | PR #5 rebased onto `e9ae1ac` | DIRTY/CONFLICTING; superseded by #15 | Still open; should be closed as duplicate with #5. |
| #11 | `risk-map-spatial` | +588/-4, 4 files | CLEAN/MERGEABLE; overlaps `web/game.js` with #9/#10/#15 | Unchanged from loop 3; needs browser/phone canvas + draw-cost check. |
| #10 | `sound-weather-layers` | +700/-3, 4 files | CLEAN/MERGEABLE; overlaps `web/game.js` with #9/#11/#15 | Unchanged from loop 3; needs listen + phone ride; no standalone Node test file. |
| #9 | `hazard-needs-clock` | +242/-16, 4 files | CLEAN/MERGEABLE; overlaps `web/game.js` with #10/#11/#15 | Unchanged; phone check pending; body says rebase after #15 merges. |
| #5 | `layout-ground-authority` | +450/-122, 5 files | DIRTY/CONFLICTING; superseded by #15 | Still open; owner should close. |

Lane summary: no open PR touches `assets/` or `models/`; house lot `(2196,-2446)` untouched. `web/game.js` remains the contended shared file (#9, #10, #11, #15); #14 and #15's dropped audit slice avoid tools collisions now that PR #12 landed.

### Existing tests (base `b8e1b6a`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 2.01s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted). No failures.
- `python -m pytest tools/test_layout_audit.py -q` (new file merged by PR #12; not collected by default `pytest tests`) -> **5 passed** in 12.44s. Gate passes.
- `node --check web/game.js` (`b8e1b6a`) -> OK.

### Guided route

`git diff --stat e9ae1ac b8e1b6a` changes only `docs/qa-log.md` and `tools/*` (audit tool + README + tests) — no runtime web files changed. Loop 2 route result therefore still applies to `b8e1b6a`: First cache 13.8 m from spawn; default base site `us72-strip-placeholder` `(2180,-2650)` still triggers `Hazard: -10 health` (PR #9 unmerged). Not re-walked in browser this loop.

### Top 3 issues (ranked)

1. **Duplicate/superseded PRs #5 and #13 are still OPEN** (both `DIRTY`/conflicting) while #15 is the clean rebased replacement; close #5/#13 to avoid accidental merge, and merge #15 before #9/#10/#11 (shared `web/game.js`, one at a time with rebase).
2. **Base-site hazard + placeholder name still live on base `b8e1b6a`** (PR #9 unmerged; needs phone check).
3. **Unverified device-facing work on #10/#11/#14/#15** — #10 listen + phone ride, #11 canvas sizing/tap targets/draw cost, #15 phone ride spawn->base dawn/night, #14 review-only tool.

### Status / stopping point

Loop 4 complete; no code files changed. QA log updated on `qa/third-agent` on top of latest base `b8e1b6a`; PR #8 already merged, so this push needs a fresh QA docs PR. Next loop: fetch latest, review newly merged PRs and any fresh PRs, re-run tests and (when runtime code changes) the route check.

## Loop 5 — 2026-12-16

Head: `d39c794` (merge of PR #15 ground authority with reseat; QA branch merged base at `29a2fca`)
| PRs checked: 6 open (#19, #18, #17, #16, #14, #11) | Tests: 58 passed, 1 skipped + tools 5 passed | Route: first cache 14 m; base hazard still live; HUD prompt/guide overlap at 800x482 | Overlaps: #17/#18/#11 all touch `web/game.js`; #19 is model-lane only | Top issue: base-site hazard + placeholder still live on base (fix in unmerged #17)

Fetch: base advanced `b8e1b6a -> d39c794` (PR #15 merged; PR #5/#13 closed; PR #9/#10 closed as superseded by rebased #17/#18). QA branch merged latest base (`29a2fca`) before tests and browser run.

### Open PRs checked

| PR | Branch | Files | Lane / overlap | Notes |
|----|--------|-------|----------------|-------|
| #19 | `model/batch-3-buildings` | +139/-131, 40 files: `models/*` (5 building GLBs + police-cruiser GLB, `manifest.json`, `README.md`, 32 phone 390x844 screenshots, delete `sunshine-car-wash/skip-list.md`), `COORDINATION.md` (+27 append only) | **Model lane only** (`models/` + COORDINATION status lines); no `web/`, `tools/`, `index.html`, `assets/`, `data/`; no overlap with any open PR | CLEAN/MERGEABLE. Batch 3 ink-and-paint pass. Body claims `verify_game_glb.py` PASS all six, part-accounting negative test passes, live capture all six `new:<id>` with 0 warnings/failed. Known exception: police-cruiser uses 8 draws (paint+ink+glass+taillight+4 wheel meshes) not the static 3-draw gate; height/footprint diffs noted. Not verified: live Pages/phone ride, collision, touch targets. Verifier tooling lives outside repo; not run here. |
| #18 | `sound-weather-layers-2` | +700/-3, 4 files: `web/game.js` (+48/-3), `web/sound_layers.js` (305), `web/weather_systems.js` (231), `web/sound_weather_test.html` (116) | Web/Muse; CLEAN/MERGEABLE; overlaps `web/game.js` imports with #17/#11 | PR #10 rebased onto `d39c794` (head `5de8315`). Same contents as loop 3; procedural WebAudio on master gain, seeded weather; needs listen + phone ride; no standalone Node test file. |
| #17 | `hazard-needs-clock-2` | +242/-16, 4 files: `data/game/base_sites.json` (name only), `web/game.js` (+50/-15), `web/hazard_needs.js` (111), `web/hazard_needs_test.html` (80) | Web/Muse; CLEAN/MERGEABLE; overlaps `web/game.js` imports with #18/#11 | PR #9 rebased onto `d39c794`, import conflict resolved keeping `ground_authority` + `hazard_needs`. Same behavior as loop 2: telegraph warning, base-lot suppression, halved needs (0.06/0.09), `clockCredit` 0.05 s stall cap. Body merge order: #14, this, then sound/weather rebase. Phone ride still unverified. |
| #14 | `building-classification` | +72: `tools/classify_buildings.py` | Tools/Muse; CLEAN/MERGEABLE; merged base `d39c794` | Unchanged from loop 4; proposals-only tool, no test file. |
| #11 | `risk-map-spatial` | +588/-4, 4 files: `web/game.js` (+14), `web/risk_map_spatial.js` (416), `web/risk_map_spatial_test.html` (64), `web/risk_map_ui.js` (+94/-4) | Web/Muse; CLEAN/MERGEABLE; overlaps `web/game.js` with #17/#18 | Merged base `d39c794` (head `c47d544`); same contents as loop 3; canvas sizing/tap targets/draw cost unverified on phone. |
| #16 | `qa/third-agent` | `docs/qa-log.md` only | QA lane; none | This log |

Lane summary: #19 is the first model-lane PR checked; it stays inside `models/` + `COORDINATION.md` (appends a model batch 3 section, leaves Muse lines intact) and does not touch the house lot `(2196,-2446)` or `assets/`. All web PRs (#17, #18, #11) still share `web/game.js` and must merge one at a time with a rebase.

### Existing tests (base `d39c794`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 5.55s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted). No failures.
- `python -m pytest tools/test_layout_audit.py -q` -> **5 passed** in 22.43s.
- `node --check` OK on `web/game.js`, `web/ground_authority.js`, `web/collision_slide.js`, `web/loot_director.js`.

### Guided route re-check (browser, fresh profile, 800x482 viewport, base `d39c794` with PR #15 merged)

1. **Spawn** `(1500, -2405)`: "Grab your board / Step 1 of 6 · 3 m". First sampled frame sat at DEM height `z = -16.91`; once the terrain mesh finished loading the player was reseated to `z = -18.242`, matching `groundAuthority.height(1500,-2405)` exactly (dz 0). Ground authority upgrade+reseat works on base.
2. **Step 2** after stepping on the board: "Find a loot spot / Step 2 of 6 · 14 m", target loot node #6 ("First cache") at `(1510.7, -2396)`, ~14 m from spawn. Loot target coordinates shifted slightly from loop 2 (`1511.7,-2397.4`), still well under the 50 m target.
3. **At first cache** `(1510.7, -2396)`: guide reads "Step 2 of 6 · Here"; ground `z = -17.11` on first probe then reseated; **HUD overlap at 800x482**: the in-world `TAP USE · Search the First cache` prompt renders behind the centered guide panel, with only the right portion of the prompt visible. Fields remain pale/washed-out green-brown. (At 1000x700 in loop 2 there was no overlap.)
4. **Default base site** `(2180, -2650)`: still `us72-strip-placeholder` ("US-72 strip placeholder site"); teleporting there triggers `Hazard: -10 health` repeatedly (health 100 -> 90 -> 80 across probes, no warning telegraph) and the view is a pale flat field. Both fixes remain only in unmerged PR #17.
5. **Console**: 16 info messages, 0 errors/warnings. Only auto-quality downgrades (`fps 4-5`, pixelRatio/shadow steps) from the headless tab.
6. **Not verified this loop:** full ridden traversal with interaction/steering, portrait 390x844 phone layout, #17/#18/#19 branch behavior on device.

### Top 3 issues (ranked)

1. **Base-site hazard + placeholder name still live on base `d39c794`** — repeated `-10 health` at `(2180,-2650)` with no telegraph; PR #17 fixes both but is unmerged and still needs a phone check.
2. **HUD overlap at 800x482** — `TAP USE` in-world prompt sits behind the guide panel at the first cache; pale fields remain. Needs a layout check at smaller/phone viewports.
3. **Unmerged web PR stack + device checks** — #17, #18, #11 all modify `web/game.js`; merge serially and rebase. #18 needs audio listen/phone ride, #11 phone canvas/tap/draw-cost check, #19 needs owner acceptance of police-cruiser 8-draw exception and live phone check of the six batch 3 models.

### Status / stopping point

Loop 5 complete; no code files changed. QA log updated on `qa/third-agent` on top of `d39c794`, pushed to PR #16. Next loop: fetch latest, review newly merged PRs (#17/#18/#19 possibly), re-run tests and route checks when runtime files change.

## Loop 6 — 2026-12-16

Head: `097440f` (merges PR #17 hazard/needs/clock + PR #14 building classification, on top of PR #19 models merged in `f8a2c02`)
| PRs checked: 5 open (#22, #21, #20, #18, #11; #22/#21 opened during log write-up) | Tests: 58 passed, 1 skipped + tools 5 passed | Route: first cache ~17 m; **base hazard + placeholder fixed on base**; HUD overlap remains at 800x482 | Overlaps: #22/#18/#11 touch `web/game.js`; #20/#21 add new files only | Top issue: #22 highway crash fix (shared `game.js`) needs phone verify; #18 CONFLICTING after #17

Fetch: base moved `d39c794 -> f8a2c02 -> 097440f` during the loop. Merged: PR #16 (this QA log incl. loops 2-4; loop 5 commit `5c1ae57` also landed in it), PR #19 (models batch 3 + police cruiser), PR #14 (building classification tool), PR #17 (hazard telegraph, base-lot safety, halved needs, hitch-proof clock).

### Open PRs checked

| PR | Branch | Files | Lane / overlap | Notes |
|----|--------|-------|----------------|-------|
| #22 | `highway-crash-far-plane` | +56/-13, 4 files: `web/game.js` (+18/-3), `web/visual_atmosphere.js` (+10/-10), `tools/test_highway_crash.py` (27 new), `COORDINATION.md` (+1) | Web/Muse; CLEAN/MERGEABLE; **overlaps `web/game.js`** with #18/#11 | Highway skate crash fix: camera far plane 6000 -> 950 (fog hides past ~760), sky dome/stars/moon/sun-glow/clouds rescaled inside 950; `frame()` catches errors to HUD + `__rsw.lastFrameError` instead of freezing; webgl context lost/restored handling. Body claims 3/3 regression tests (new `tools/test_highway_crash.py`, not in default `pytest tests` path), headless browser repro blocked; **needs phone verify** ride US-72 east past strip dawn+night. |
| #21 | `placement-hooks-overrides` | +596/-0, 3 files: `tools/placement_hooks.py` (230 new), `tools/apply_classification_overrides.py` (180 new), `tools/test_placement_hooks.py` (186 new) | Tools/Muse only; CLEAN/MERGEABLE; no overlap with open PRs | Tools-only; no `web/`, assets, data edits at rest. `placement_hooks.py` outputs deterministic driveway/sign/parked-car hooks from audit logic (`--check` invariants); `apply_classification_overrides.py` converts PR #14 classifier output to overrides shape, dry-run by default, `--write` required, hand entries win. Body says tests via local harness (7 pass, 1 skip; pytest unavailable in their VM); tests live in `tools/`, not collected by default `python -m pytest tests -q`. Not run here. |
| #20 | `mend-rain-logic` | +1092: `web/mend_building.js` (663 new), `web/rain_particles.js` (214 new), `web/mend_rain_test.html` (215 new) | Web/Muse; CLEAN/MERGEABLE; **no `web/game.js`** and no overlap with open PRs | Pure unwired logic: 2 m grid 8x8 plot, 64 cap split, tiers/costs/HP, paint-a-run undo, remove/refund during base phase, support rule, comfort, interest score, soft raid outcome; rain particle state + pale-fields palette + `atmosphereForRain` (exported only, not applied). Self-check page claims 35 assertions run under Node (not run here; no runtime/test integration yet). Uncalibrated tuning; no save/load/ghost UI. |
| #18 | `sound-weather-layers-2` | +700/-3, 4 files: `web/game.js` (+48/-3), `web/sound_layers.js`, `web/weather_systems.js`, `web/sound_weather_test.html` | Web/Muse; **DIRTY/CONFLICTING** after #17 merged | Rebased head `5de8315` was clean on `d39c794`; #17 also edits the `web/game.js` import block/init. Needs rebase onto `097440f`; with #22 also editing `game.js`, merge one then rebase the other. Still needs audio listen + phone ride. |
| #11 | `risk-map-spatial` | +588/-4, 4 files: `web/game.js` (+14), `web/risk_map_spatial.js`, `web/risk_map_spatial_test.html`, `web/risk_map_ui.js` (+94/-4) | Web/Muse; CLEAN/MERGEABLE after #17 merged (head `c47d544`) | Same contents as loop 3; still overlaps `web/game.js`; canvas sizing/tap targets/draw cost unverified on phone. |

Lane summary: no open PR touches `assets/` or `models/` now that PR #19 merged; house lot `(2196,-2446)` untouched. #20/#21 avoid `web/game.js`, so only #22/#18/#11 contend for it.

### Existing tests (base `097440f`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 12.62s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted). No failures.
- `python -m pytest tools/test_layout_audit.py -q` -> **5 passed** in 36.23s.
- `node --check` OK on `web/game.js` and `web/hazard_needs.js`.

### Guided route re-check (browser, fresh profile, 800x482, base `097440f`)

1. **Spawn** `(1500,-2405)`: "Grab your board / Step 1 of 6 · 3 m". Default site now reports name **"US-72 strip camp"** (id remains internal `us72-strip-placeholder`). Spawn `z=-17.98`.
2. **Step 2** after stepping on board: "Find a loot spot / Step 2 of 6 · 17 m", target loot node #16 ("First cache") at `(1494.5,-2392.1)`, ~17 m from spawn. Loot target coordinates vary slightly between loads (14–17 m) but stay well under 50 m.
3. **At first cache** `(1494.5,-2392.1)`: guide "Step 2 of 6 · Here"; player `z = -17.85635` matches `groundAuthority.height` exactly (dz 0). **HUD overlap persists at 800x482**: `TAP USE · Search the First cache` prompt renders behind the guide panel. Fields still pale/washed-out.
4. **Base lot centre** `(2180,-2650)`: **hazard fix confirmed on base** — health stayed **100** over 8+ s at the lot centre (previously dropped 100 -> 90 -> 80), toast was `Map: The Strip discovered` (no `Hazard: -10 health`), display name **"US-72 strip camp"**. Ground `z = -9.4056` matches groundAuthority. Flat pale slab/field still visually pale.
5. **Needs** (halved on base): hunger/thirst moved from 80 to ~78.5/77.7 across ~25 s of probes with clock hitch cap active; no dehydration/starving toast.
6. **Console**: 0 errors/warnings (info only; same headless auto-quality downgrades).
7. **Not verified this loop:** full route riding with steering, portrait 390x844 phone layout, hazard telegraph on a non-base hazard/on phone, PR #20/#18/#11/#22/#21 branch behavior.

### Top 3 issues (ranked)

1. **PR #22 highway crash fix touches shared `web/game.js` and needs phone verify** — camera far 6000->950 + frame-loop error survival; merge it early (real crash fix) and rebase #18/#11 after; #18 is currently CONFLICTING after #17 and also edits `web/game.js` imports/init.
2. **HUD overlap at 800x482 persists on base** — `TAP USE` in-world prompt renders behind the guide panel at the first cache; pale fields remain washed out. Need layout fix/phone viewport check.
3. **New PRs #20/#21 are not exercised by default tests** — #20 (1092 lines mend/rain logic) only has a self-check HTML page with uncalibrated tuning; #21 adds 596 lines of tools/tests outside `pytest tests` path (body ran them via harness only). Both need explicit test runs when touched.

### Status / stopping point

Loop 6 complete; no code files changed. QA log updated on `qa/third-agent` on top of `097440f`; PR #16 merged with loop 5, so this push needs a fresh QA docs PR. Next loop: fetch latest, review newly landed/open PRs, re-run tests and route checks when runtime changes.

## Loop 7 — 2026-12-16

Head: `097440f` (unchanged from loop 6; fresh fetch)
| PRs checked: 8 open (#25, #24, #23 own, #22, #21, #20, #18, #11) | Tests: unchanged from loop 6 on identical base (58 passed, 1 skipped + tools 5 passed) | Route: unchanged from loop 6 (first cache ~17 m; base hazard fixed at camp; HUD overlap at 800x482) | Overlaps: #25 touches shared `web/game.js` plus `base.js`/`base_build.js`/`guided_start.js`/`survival_save.js`/data; #24 and #25 both rewrite `COORDINATION.md` | Top issue: #25 changes default site to new Lee Street house and guided start to ~1 km route, touching shared web files; needs phone verify and merge coordination

New PRs opened since loop 6: **#25** (base house on Lee Street, model + web integration) and **#24** (models batch 3 audit fixes). #25's check completed SUCCESS and is now CLEAN/MERGEABLE. Base did not move during the loop, so no runtime re-check or test re-run was needed.

### Open PRs checked

| PR | Branch | Files | Lane / overlap | Notes |
|----|--------|-------|----------------|-------|
| #25 | `feat/base-house-lee-st` | +1709/-52, 12 files: `COORDINATION.md`, `data/game/base_pieces.json` (+board_rack), `data/game/base_sites.json` (+`lee-st-house` site at (2196,-2446)), `web/base.js`, `web/base_build.js`, `web/base_house_site.js` (806 new), `web/game.js` (+375/-21), `web/guided_start.js`, `web/ids.js`, `web/model_pack.js`, `web/road_route.js` (249 new), `web/survival_save.js` | Model house + Web/Muse integration; CLEAN/MERGEABLE; **overlaps `web/game.js`** with #22/#18/#11 and **COORDINATION.md** with #24 | Adds boarded Lee Street base house at (2196,-2446): 16x16 m lot, barricadeable door/2 windows with tiers+HP, workbench/board_rack/garden anchors, 2 m grid/rotate/ghost/64 cap/undo/refund, stand-in house mesh with GLB swap hook (real `models/base-house/base-house.glb` absent). **Default site changes**: `defaultProfile`/`normalizeProfile` fallback now `lee-st-house`; `normalizeBaseV2` piece cap 400->64. New `road_route.js` pure road-first waypoint helper; guided start now routes spawn -> house door (~1000-1030 m, ~135 s simulated at ~8 m/s per body). Body claims node --check, pytest 58/1, survival HUD self-check 28, browser iframe 390x844/844x390 checks, wall collisions, touch >=44px, HUD non-overlap; screenshots untracked in `shots/`. Not verified: real GLB swap, real touch drag-paint, 64-piece filled cap, board buff speed, physical phone. |
| #24 | `model/batch-3-audit-fixes` | +40/-25, 33 files: `COORDINATION.md` (+21/-13), `models/README.md` (+19/-12), 31 `models/screenshots/*.png` updated + `high-school-close-390x844.png` added; **no GLB/manifest changes** | Model lane (+COORDINATION); CLEAN/MERGEABLE; overlaps `COORDINATION.md` with #25 (both rewrite the header/status lines) | Follow-up to merged PR #19: palette-compressed all 31 captures (13.6 MB -> 4.4 MB), reframed commercial/pinewood/high-school, README corrections (police-cruiser source names kept, tooling lives in model workspace, self-storage footprint mismatch note). Still open per body: police-cruiser 8-draw waiver; self-storage visible 41.3x21.1 m vs Muse placement footprint `[56,30]` (not edited). Not verified: live Pages/phone ride/collision/touch. |
| #23 | `qa/third-agent` | `docs/qa-log.md` only | QA lane; none | This log (loop 6 + this loop). |
| #22 | `highway-crash-far-plane` | +56/-13, 4 files: `web/game.js`, `web/visual_atmosphere.js`, `tools/test_highway_crash.py`, `COORDINATION.md` | Web/Muse; CLEAN/MERGEABLE; overlaps `web/game.js` with #25/#18/#11 | Unchanged; highway crash fix still needs phone ride past strip dawn+night. |
| #21 | `placement-hooks-overrides` | +596, 3 tools files | Tools/Muse; CLEAN; no overlap | Unchanged; tools tests outside default pytest path. |
| #20 | `mend-rain-logic` | +1092, 3 web files | Web/Muse; CLEAN; no `web/game.js` | Unchanged; pure unwired logic, only self-check HTML. |
| #18 | `sound-weather-layers-2` | +700/-3, 4 files | Web/Muse; **DIRTY/CONFLICTING** | Still conflicting after #17; needs rebase (and now also would collide with #25/#22 `game.js` work) + listen/phone ride. |
| #11 | `risk-map-spatial` | +588/-4, 4 files | Web/Muse; CLEAN/MERGEABLE; overlaps `web/game.js` | Unchanged; still needs phone canvas/tap/draw-cost check. |

Lane summary: #25 is the first house-lot PR (it now touches `data/`, `web/`, and shared `web/game.js` in addition to the model side); #24 stays model/docs-only. No open PR touches `assets/`. `web/game.js` is contended by #25, #22, #11 (and #18 when rebased); `COORDINATION.md` is touched by #25 and #24.

### Existing tests (base `097440f`)

Base is byte-identical to loop 6, where `python -m pytest tests -q -rs` -> **58 passed, 1 skipped**, `python -m pytest tools/test_layout_audit.py -q` -> **5 passed**, and `node --check web/game.js` + `web/hazard_needs.js` passed. Not re-run because no base commit changed; PR branches #25/#24 not run here.

### Guided route

Base unchanged from loop 6: spawn -> board (3 m) -> First cache ~17 m; base lot `us72-strip-placeholder` (display "US-72 strip camp") hazard-free (health stayed 100); HUD `TAP USE` prompt still overlaps guide panel at 800x482, fields pale. **Not yet on base:** #25 would move the default site to `lee-st-house` at (2196,-2446) and guide the player ~1 km to its door.

### Top 3 issues (ranked)

1. **PR #25 changes the default base site and guided route on shared web files** — new default `lee-st-house` at (2196,-2446), piece cap 400->64 on load, guided start now a ~1 km road route to the house door; touches `web/game.js`, `base.js`, `base_build.js`, `guided_start.js`, `survival_save.js`, `data/`. Needs real phone run (spawn->door, house collisions, barricades, HUD at 390x844) before merge, and rebase/order with #22/#11/#18 + COORDINATION overlap with #24. A 1 km guided trip may itself be a new-player friction point vs the current close cache/lot — verify ride time and arrow behavior on phone.
2. **`web/game.js` stack + #18 still CONFLICTING** — merge order suggested: #22 crash fix, #25 house (or vice versa), then rebase #11/#18; #18 has been conflicting since #17 landed.
3. **HUD overlap at 800x482 + pale fields remain live on base** — `TAP USE` in-world prompt behind guide panel at first cache; `Pale fields` palette exists only in unwired #20, not applied.

### Status / stopping point

Loop 7 complete; no code files changed. QA log updated on `qa/third-agent` on top of `097440f`; pushed to open PR #23. Next loop: fetch latest (base may take #22/#24/#25), review merged changes and re-run tests + browser route when runtime changes.

## Loop 8 — 2026-12-16

Head: `25d1d8a` (**PR #25 merged** into base during loop 7 push; QA branch merged base and carries docs only)
| PRs checked: 7 open (#24, #23 own, #22, #21, #20, #18, #11) | Tests: 58 passed, 1 skipped + tools 5 passed | Route: First cache **14.5 m**; **default site is now Lee Street base house (2196,-2446)**; base hazard-free (health 100); console 404 for missing `base-house.glb` | Overlaps: #22/#18/#11 still touch `web/game.js`; #24 rewrites `COORDINATION.md` | Top issue: live base requests missing `models/base-house/base-house.glb` (404) and falls back to stand-in; #18 still CONFLICTING

Base advanced `097440f -> 25d1d8a` (merge of PR #25: boarded base house on Lee Street, barricades, guided base route). QA branch merged latest base before tests and browser run. Open PRs: #24 (`model/batch-3-audit-fixes`, UNKNOWN mergeable pending recompute after base move), #23 (this log), #22, #21, #20, #18 (still CONFLICTING), #11.

### Existing tests (base `25d1d8a`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 3.43s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted). No failures.
- `python -m pytest tools/test_layout_audit.py -q` -> **5 passed** in 11.56s.
- `node --check` OK on `web/game.js`, `web/base_house_site.js`, `web/road_route.js`, `web/base.js`, `web/base_build.js`, `web/guided_start.js`, `web/survival_save.js`.

### Guided route re-check (browser, fresh profile, 1000x700, base `25d1d8a`)

1. **Spawn** `(1500,-2405)`: "Grab your board / Step 1 of 6 · 3 m". Save `rsw.survival.v2` `base.siteId` is now **`lee-st-house`**; default site reports **"Lee Street base house"** centre `(2196,-2446)` (metrics say ~1000 m / ~139 s route from spawn).
2. **Step 2** after stepping on board: "Find a loot spot / Step 2 of 6 · 14 m", target loot node #2 ("First cache") at `(1489.0,-2413.6)`, **14.5 m** from spawn. At cache `(1000x700)`: guide "Step 2 of 6 · Here", `TAP USE · Search the First cache` prompt sits below the guide panel (no overlap at this viewport), ground `z=-17.883` matches groundAuthority.
3. **Base lot** `(2196,-2446)`: arrives at the boarded Lee Street house stand-in (cream wall, boarded window visible), **health stayed 100** over 8+ s, no hazard toast, `use` label "Use", ground `z=-9.2325` matches groundAuthority. `Step 2 of 6` remains because the Search action wasn't performed (teleport probe).
4. **Console/network:** one **404 error: `/models/base-house/base-house.glb`** — real house GLB absent (PR body: stand-in used; swap hook present), so every fresh load hits a missing-model request and falls back. No other errors/warnings.
5. **HUD:** at 1000x700 the guide and in-world prompt do not overlap; 800x482 overlap reported in loop 6 still stands from earlier viewport, not re-checked here.

### Top 3 issues (ranked)

1. **Missing `models/base-house/base-house.glb` (404) on live base `25d1d8a`** — PR #25 merged with the stand-in house and absent GLB; every load requests a missing file and logs a console 404. Land the real GLB (or gate the swap fetch) and verify the house visuals on phone.
2. **`web/game.js` PR stack: #18 still CONFLICTING, #22/#11 CLEAN** — merge #22 (highway crash fix) and #11/#18 serially with rebases; #24 also needs rebase/recheck of `COORDINATION.md` after #25 landed.
3. **Device verification debt** — #25 guided ~1 km spawn->house route, barricadeable openings, 64 cap/undo and touch targets only verified in desktop/iframe checks per PR body, not physical phone; #22 highway crash fix also still awaits phone ride.

### Status / stopping point

Loop 8 complete; no code files changed. QA log updated on `qa/third-agent` on top of `25d1d8a`; pushed to open PR #23. Next loop: fetch latest (check whether base moved again / #24/#22 merged), review new PRs, re-run tests and route.

## Loop 9 — 2026-12-16

Head: `a3ed61d` (PRs **#11** risk-map spatial, **#20** mend/rain pure logic, **#21** placement hooks merged; QA #23 merged)
| PRs checked: 4 open (#24, #22, #18, own #26) — **all three code PRs now CONFLICTING** | Tests: 58 passed, 1 skipped + layout audit 5 passed + placement hooks 7 passed, 1 skipped | Route: first cache 13.1 m; Lee St house default; health 100 at base | Overlaps: #22/#18 both conflict on `web/game.js`; #24 conflicts on `COORDINATION.md` | Top issue: every open non-QA PR is now CONFLICTING after the latest merge batch

Base moved `25d1d8a -> a3ed61d` merging PR #11 (risk map spatial canvas), PR #20 (mend building + rain particle pure logic; unwired), PR #21 (placement hooks tools + overrides applier). QA branch merged latest base (`a3ed61d`) before tests and browser run.

### Open PRs checked

| PR | Branch | State | Overlap / note |
|----|--------|-------|----------------|
| #24 | `model/batch-3-audit-fixes` | **DIRTY/CONFLICTING** | Was CLEAN before COORDINATION.md changed via #25/#23/#21/#20/#11; README/screenshots need rebase (no GLB/manifest files). |
| #22 | `highway-crash-far-plane` | **DIRTY/CONFLICTING** | Highway crash fix (`web/game.js` camera far/frame catch, `visual_atmosphere.js`, new `tools/test_highway_crash.py`); now conflicts on `web/game.js` after #25/#11. Still needs rebase + phone ride. |
| #18 | `sound-weather-layers-2` | **DIRTY/CONFLICTING** | Sound/weather modules (`web/game.js` imports/init); conflicting since #17; needs rebase + listen/phone ride. |
| #26 | `qa/third-agent` | CLEAN/MERGEABLE | This log (loop 8+9 docs only). |

All merged batch this cycle: #11 risk map spatial (canvas over list, fallback kept), #20 mend-don't-build + rain state (unwired, `web/mend_building.js`, `web/rain_particles.js`, self-check page), #21 `tools/placement_hooks.py` + `tools/apply_classification_overrides.py` + `tools/test_placement_hooks.py`, #23 QA log.

### Existing tests (base `a3ed61d`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 2.19s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted).
- `python -m pytest tools/test_layout_audit.py -q` -> **5 passed** in 13.93s.
- `python -m pytest tools/test_placement_hooks.py -q` -> **7 passed, 1 skipped** in 5.62s (new tool test merged by #21).
- `node --check` OK on `web/game.js`, `web/risk_map_spatial.js`, `web/risk_map_ui.js`, `web/mend_building.js`, `web/rain_particles.js`.

### Guided route + Risk Map re-check (browser, fresh profile, 1000x700, base `a3ed61d`)

1. **Spawn** `(1500,-2405)`: "Grab your board / Step 1 of 6 · 3 m"; site `lee-st-house` "Lee Street base house"; health 100.
2. **Step 2**: "Find a loot spot / Step 2 of 6 · 13 m", target loot node #4 ("First cache") at `(1494.1,-2417.7)`, **13.1 m** from spawn. At cache: "Step 2 of 6 · Here", `TAP USE · Search the First cache` prompt below guide panel (no overlap at 1000x700), ground matches `groundAuthority.height`.
3. **Risk Map (#11 merged):** clicking `Map` opens "Risk Map" modal on base `a3ed61d`; spatial canvas renders at 389x300 CSS (774x596 backing) with dark streets, player arrow, blue "Base" marker, POI dots, scale bar "200 m", legend, route hint, and places list below with Risk buttons. No console errors; only pre-existing 404 for `/models/base-house/base-house.glb` (missing GLB, stand-in used).
4. **Not re-checked:** 800x482 HUD overlap still from loop 6 not re-run; 390x844 portrait map canvas sizing/tap targets remain unverified on phone.

### Top 3 issues (ranked)

1. **Every open non-QA PR is CONFLICTING (#24, #22, #18)** after the #11/#20/#21/#25 merge batch — owner needs each rebased; prioritize #22 highway crash fix (real crash) then #18 audio, #24 docs/screenshots. No clean code PR is currently mergeable.
2. **Missing `models/base-house/base-house.glb` (404) still live on base `a3ed61d`** — base house renders stand-in and logs a failed request every load; land the GLB or gate the fetch.
3. **Device verification debt** — #25 Lee St house route/barricades/64-cap, #11 risk map canvas/tap/draw-cost on phone, #18 audio listen, #22 highway ride, and the 800x482 guide/prompt HUD overlap all remain unverified on physical phone.

### Status / stopping point

Loop 9 complete; no code files changed. QA log updated on `qa/third-agent` on top of `a3ed61d`; pushed to open PR #26. Next loop: fetch latest (rebases/merges of #24/#22/#18 possible), review them, re-run tests and route when runtime changes.

## Loop 10 — 2026-12-16

Head: `a3ed61d` (unchanged from loop 9; fresh fetch, base has not moved)
| PRs checked: 5 open (#27 new, #24, #22, #18, own #26) | Tests: 58 passed, 1 skipped + layout audit 5 passed + placement hooks 7 passed, 1 skipped | Route: **full guided chain works with real touch events** — board 3 m -> First cache 11 m -> Search (`Found 3 wood · Common`, wood 10->13) -> Step 3 "Bring the scrap to the Lee Street house · 1.0 km" -> base Step 4 "Claim the Lee Street house" -> Step 5 "Barricade the front door"; health 100, HUD no overlap at 1000x700; **missing base-house.glb 404 persists** | Overlaps: #27 touches shared `web/game.js` and `COORDINATION.md`; #24/#22/#18 still CONFLICTING | Top issue: #22 highway crash fix and #18 sound/weather remain unmerged/conflicting; #27 adds shared `game.js` wiring + 10k-line generated placement data needing phone browser visual/collision check

### Open PRs checked

| PR | Branch | State | Files / lane overlap | Notes |
|----|--------|-------|----------------------|-------|
| #27 | `placement-consumer` | CLEAN/MERGEABLE; Pages check SUCCESS | +11050/-1, 9 files: **new** `data/game/placement.json` (+10224, 184 street signs / 196 parked cars / 374 driveway aprons), `tools/build_placement_data.py`, `tools/test_build_placement_data.py`, `tools/test_placement_consumer.mjs`, `web/placement_consumer.js` (+316), `web/placement_consumer_test.html`, `tools/placement_hooks.py` (+10 road_end), **`web/game.js` (+20/-1)**, **`COORDINATION.md` (+16)** | Consumer for PR #21 hooks: 6 instanced meshes, no assets, car colliders = visible body footprint only while visible, seats/reseats via groundAuthority, sanitizer rejects records inside 30 m of base lot; `game.js` wiring is import + non-blocking fetch + hide with Blender map + town-mesh exclusion + `__rsw.placement`. Body claims tools 15 passed/1 skipped, node test ALL PASS, placement checks pass, pytest 57 passed/1 skipped/1 pre-existing `bank_sign.png` fail in sparse worktree. Not merged; branch tests not run here; **in-browser visual + phone verification still owed**. |
| #24 | `model/batch-3-audit-fixes` | **DIRTY/CONFLICTING** | models README/screenshots + `COORDINATION.md` | Unchanged; needs rebase after #25/#23/#21/#20/#11 churn. |
| #22 | `highway-crash-far-plane` | **DIRTY/CONFLICTING** | `web/game.js`, `web/visual_atmosphere.js`, `tools/test_highway_crash.py`, `COORDINATION.md` | Unchanged; real highway crash fix still awaits rebase + phone ride. |
| #18 | `sound-weather-layers-2` | **DIRTY/CONFLICTING** | `web/game.js`, `web/sound_layers.js`, `web/weather_systems.js`, test page | Unchanged; needs rebase + audio listen/phone ride. |
| #26 | `qa/third-agent` | CLEAN/MERGEABLE | `docs/qa-log.md` only | This QA log. |

### Existing tests (base `a3ed61d`)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 7.54s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted).
- `python -m pytest tools/test_layout_audit.py tools/test_placement_hooks.py -q` -> **12 passed, 1 skipped** in 58.43s (layout audit 5 + placement hooks 7 passed, 1 skipped).
- `node --check` passed in loop 9 on unchanged files `web/game.js`, `web/risk_map_spatial.js`, `web/risk_map_ui.js`, `web/mend_building.js`, `web/rain_particles.js`.

### Guided route re-check (fresh profile, 1000x700, base `a3ed61d`)

1. **Spawn** `(1500,-2405)`: "Grab your board / Step 1 of 6 · 3 m"; default site `lee-st-house` "Lee Street base house"; health 100. Note: first `Begin · Survival` tap ~7 s after reload in headless left `mode=title` (title screen visible, likely module init still settling); second tap started play cleanly.
2. **Board**: teleport to board target completed Step 1 -> "Find a loot spot / Step 2 of 6 · 11 m", first loot node #9 ("First cache") at `(1506.4,-2417.5)`. At cache: meta "Here", `#use-btn` label "Search" enabled, `survivalUseAction()` kind `search`.
3. **Loot with real touch path**: dispatched `pointerdown` + `pointerup` (pointerId 7, pointerType touch) on `#use-btn` — note `.click()` alone triggers nothing because the handler listens to pointerdown/up. Result after ~0.3 s: guide Step 3 "Bring the scrap to the Lee Street house / Step 3 of 6 · 1.0 km" (route next `(1508.7,-2407.4)`, route distance 1031 m), toast `Found 3 wood · Common`, wallet wood 10 -> 13, loot profile recorded search + discovery -> **earlier "loot click does nothing" was a probe artifact, not a game bug**.
4. **Base arrival**: teleport to `(2195,-2446)` advanced Step 2 -> Step 3 "Claim the Lee Street house / Step 4 of 6 · Here", then Step 4 -> Step 5 "Barricade the front door / Step 5 of 6 · Here"; grounded `z=-9.1997` matches `groundAuthority.height`; health stayed **100** over ~10 s (hunger 80->77.2, thirst 80->75.9); "Build base / Build, open, repair or remove pieces" prompt and stand-in boarded house visible; guide and in-world prompt did not overlap at 1000x700.
5. **Console/network**: only error is the pre-existing **404 `/models/base-house/base-house.glb`** on every load (missing GLB, stand-in used); no JS exceptions. Network requests otherwise 200.

### Top 3 issues (ranked)

1. **Open code PRs #24/#22/#18 all remain CONFLICTING; #27 is new/clean but touches shared `web/game.js` + commits 10,224-line generated `data/game/placement.json`** — merge order needed (#22 highway crash fix still the oldest crash fix; #27 after/rebase against #22/#25), plus browser visual + phone check for new signs/cars/aprons and collider behavior. #18 still needs rebase.
2. **Missing `models/base-house/base-house.glb` (404) still live on base `a3ed61d`** — base house renders stand-in; every fresh load logs console error and fetches a missing asset.
3. **Device verification debt** — Lee St 1.0 km guided route/barricade step, risk map touch controls/draw cost, #18 audio listen, #22 highway ride, and 800x482 HUD overlap + pale fields (not rechecked this loop) remain unverified on physical phone.

### Status / stopping point

Loop 10 complete; no code files changed. QA log updated on `qa/third-agent` on top of `a3ed61d`; pushed to open PR #26. Next loop: fetch latest (base may move as PRs merge/rebase), review changed PRs, re-run tests and route when runtime changes.

## Loop 11 — 2026-12-16

Head: `a3ed61d` (unchanged; fresh fetch — base did not move)
| PRs checked: 7 open (#29 new, #28 new/rebased, #27, #24, #22 superseded, #18 superseded, own #26) + unopened remote branch `sound-weather-rebase` | Tests: 58 passed, 1 skipped + tools 12 passed, 1 skipped | Route: unchanged from loop 10 on identical base (full touch-pointer route still passes; base-house.glb 404 persists) | Overlaps: #28/#29/#27 all touch `web/game.js`; #27/#28 touch `COORDINATION.md`; #29 also touches merged `web/mend_building.js`; `sound-weather-rebase` stacks on #28 | Top issue: rebased replacements are ready (#28 supersedes #22, `sound-weather-rebase` supersedes #18, new #29 rain/mend gap) but old #22/#18 remain open/conflicting and `sound-weather-rebase` has no PR yet; merge serially through shared `web/game.js`

### Open PRs / branches checked

| Item | Branch | State | Files / lane overlap | Notes |
|------|--------|-------|----------------------|-------|
| #29 | `rain-mend-gaps` | CLEAN/MERGEABLE; Pages check SUCCESS | +251/-1, 4 files: **new** `web/rain_hook.js` (+82), **new** `tools/test_rain_hook.mjs` (+96), `web/game.js` (+56/-1), `web/mend_building.js` (+17) | Rain/Mend gaps: `interestBandForScore` maps live `duskInterest()` 0..11 scale to Quiet/Noticed/Moderate/Loud/Beacon bands and appends band line to dusk raid telegraph; board_rack comfort +1 (Mend board:2); rain_hook resolves `window.__rsw.setRainRate` override > PR #18 `__rsw.weather()` `{rainRate}` > seeded schedule from `survivalProfile.seed` (day 1 dry, ~1/3 days shower 0.30-0.65); `game.js` draws line streaks around player and exposes `__rsw.rain()`. Pure logic + static game.js checks claimed (`node tools/test_rain_hook.mjs` ALL PASS 9 checks; node --check pass; author did not run pytest). Not merged; branch tests not run here; in-browser/phone rain visuals + dusk line length unverified. |
| #28 | `highway-crash-rebase` | CLEAN/MERGEABLE; Pages check SUCCESS | +57/-13, 4 files: `web/game.js` (+18/-3), `web/visual_atmosphere.js` (+10/-10), **new** `tools/test_highway_crash.py` (+27), `COORDINATION.md` (+2) | Rebased recreation of conflicting #22 (`supersedes #22`) onto `a3ed61d`: `CAMERA_FAR=950` past max fog 760, sky/dome/stars/moon/sun glow/clouds rescaled inside 950, `frame()` catches errors (no rethrow, sets `__rsw.lastFrameError` and HUD), `webglcontextlost/restored` preventDefault + recovering message. Body: cherry-pick clean on `game.js` + `visual_atmosphere.js`, only COORDINATION resolved; `node --check` + `tools/test_highway_crash.py` 3/3 pass claimed; **needs phone ride US-72 dawn/night**. Still open sibling #22 DIRTY/CONFLICTING should be closed/superseded. |
| `sound-weather-rebase` | remote branch, **no PR** | n/a | +757/-16 vs base, 7 files: `web/sound_layers.js` (+305), `web/weather_systems.js` (+231), `web/sound_weather_test.html` (+116), `web/game.js` (+72), `web/visual_atmosphere.js` (+20), `tools/test_highway_crash.py` (+27), `COORDINATION.md` (+2) | New remote branch at `6ef4d2d` stacked on #28's `d276391` ("Layered sound + seeded gathering weather ... supersedes #18"). No PR opened yet; touches `web/game.js` + `visual_atmosphere.js` + COORDINATION.md on top of #28. #18 still open DIRTY/CONFLICTING. Needs PR + audio listen + phone ride after #28. |
| #27 | `placement-consumer` | CLEAN/MERGEABLE; Pages check SUCCESS | `web/game.js` (+20/-1), `COORDINATION.md` (+16), new `web/placement_consumer.js`, `data/game/placement.json`, tools/tests | Reviewed loop 10; unchanged; also touches shared `web/game.js`. Not yet browser/phone visual check. |
| #24 | `model/batch-3-audit-fixes` | **DIRTY/CONFLICTING** | models README/screenshots + COORDINATION.md | Unchanged; needs rebase. |
| #22 | `highway-crash-far-plane` | **DIRTY/CONFLICTING** | old highway crash branch | Superseded by #28; should be closed rather than rebased. |
| #18 | `sound-weather-layers-2` | **DIRTY/CONFLICTING** | old sound/weather branch | Superseded by `sound-weather-rebase` branch (no PR yet); should be closed once replacement PR exists. |
| #26 | `qa/third-agent` | CLEAN/MERGEABLE | `docs/qa-log.md` only | This QA log. |

### Existing tests (base `a3ed61d`, unchanged)

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** in 1.74s (skip: `tests/test_skate_kit.py:62`, kenney_suburban not extracted).
- `python -m pytest tools/test_layout_audit.py tools/test_placement_hooks.py -q` -> **12 passed, 1 skipped** in 37.51s (layout audit 5 + placement hooks 7 passed, 1 skipped).
- Browser route was not re-run: base commit and runtime files are byte-identical to loop 10, where the full touch-pointer chain passed (board -> First cache -> Search `Found 3 wood · Common` -> Step 3 1.0 km -> base Steps 4-5, health 100, only `base-house.glb` 404).

### Top 3 issues (ranked)

1. **Replacement branches are not consolidated** — #28 replaces #22 and `sound-weather-rebase` replaces #18, yet #22 and #18 remain open/conflicting and `sound-weather-rebase` has no PR. Open PR #24 also needs rebase. Owner should close superseded #22/#18, open PR for `sound-weather-rebase` after #28, and merge serially through shared `web/game.js`: #27, #28, then sound/weather branch, then #29 (which also has the PR #18 weather seam) — each touching `web/game.js` and several touching `COORDINATION.md`. #29's `mend_building.js` change also builds on merged #20.
2. **Missing `models/base-house/base-house.glb` (404) still live on base `a3ed61d`** — base house stand-in loads; every fresh page load requests missing GLB and logs console error.
3. **Device/visual verification debt grows with new slices** — #28 highway far-plane fix ride, `sound-weather-rebase` audio listen, #29 rain streak visuals/dusk objective band, #27 placement signs/cars/aprons all await real browser/phone verification; existing 800x482 HUD overlap + pale fields and Lee St guided 1 km route/barricade touch remain unverified on physical phone.

### Status / stopping point

Loop 11 complete; no code files changed. QA log updated on `qa/third-agent` on top of `a3ed61d`; pushed to open PR #26. Next loop: fetch latest (base likely to move if #28/#27/#29 merge or replacements open), review new/changed PRs, re-run tests and browser route when runtime changes.


## Loop 12 - 2026-12-16

Head: `a4cc444` (merge wave: #28, #29, #27, #24, #30 merged; #26 loop-11 log merged; superseded #22/#18 closed)
| PRs checked: 0 open after merges (consolidation review of merged #28/#29/#27/#24/#30 + closed #22/#18) | Tests: 58 passed, 1 skipped + tools 18 passed, 1 skipped + node placement consumer ALL PASS, rain hook 9/9 pass | Route: ok at 1000x700 (spawn -> board -> loot -> Lee St base; Steps 1-5, health 100) | Overlaps: none at 1000x700 | Top issue: merged runtime verified only headless desktop; phone/audio/highway/visual checks and missing `models/base-house/base-house.glb` (404) remain

### Consolidation / PRs checked

- Merged during this loop by user instruction: #28 `highway-crash-rebase` (`1cd4bc8`), #29 `rain-mend-gaps` (`b62c1b6`), #27 `placement-consumer` (rebased merge conflict in COORDINATION.md, pushed `c6950ac`, merged `a916620`), #24 `model/batch-3-audit-fixes` (rebased COORDINATION.md, pushed `6e3089e`, merged `f11cf25`), #30 `sound-weather-rebase` (new PR recreation of #18 after resolving `web/game.js` import conflict with #29, pushed `7cb35d5`, merged `a4cc444`).
- Closed superseded conflicts: #22 (superseded by merged #28), #18 (superseded by merged #30). #26 (this QA log) also merged into base before Loop 12 edits.
- Open PRs after consolidation: none.

### Existing tests on `a4cc444`

- `python -m pytest tests -q -rs` -> **58 passed, 1 skipped** (skip: `test_skate_kit.py:62` kenney_suburban not extracted).
- `python -m pytest tools/test_layout_audit.py tools/test_placement_hooks.py tools/test_build_placement_data.py tools/test_highway_crash.py -q` -> **18 passed, 1 skipped** (placement data/hooks, layout audit, highway crash tests pass).
- `node tools/test_placement_consumer.mjs` -> **ALL PASS**; `node tools/test_rain_hook.mjs` -> **ALL PASS (9 checks)**.
- `node --check` passed for `web/game.js`, `web/placement_consumer.js`, `web/rain_hook.js`, `web/mend_building.js`, `web/sound_layers.js`, `web/weather_systems.js`, `web/visual_atmosphere.js`, `web/risk_map_spatial.js`.

### Browser check (headless desktop, 1000x700, fresh localStorage, `http://127.0.0.1:8239/index.html`)

- Entered play via `#survive-btn`; default site `lee-st-house` "Lee Street base house" centre `(2196,-2446)`; spawn `(1500,-2405)` z `-17.984` matches `groundAuthority.height`; guide Step 1 "Grab your board" (3 m).
- Teleport to board target -> Step 2 "Find a loot spot" 14 m, health 100; target loot index 17 `(1489.3,-2414)`.
- Real touch pointer sequence (`pointerdown` + `pointerup`, pointerId 11, pointerType touch) on `#use-btn` consumed search: toast "Found 1 food, 1 water ? Common" (Common random roll; wood stayed 10), guide advanced to Step 3 "Bring the scrap to the Lee Street house" - 1.0 km.
- Teleport to base `(2195,-2446)` auto-advanced to Step 4 "Claim the Lee Street house", then Step 5 "Barricade the front door" (13 m); health 100, hunger 77.1, thirst 75.6; z `-9.370` matches groundAuthority height at position.
- Placement consumer loaded: counts signs 184, cars 196, aprons 374, rejected 0; `visible=false` at base location (hidden). Not yet inspected visually near roads/base-lot driveway.
- Rain hook live: `__rsw.rain()` present; `setRainRate(0.5)` -> override 0.5, rate 0.5, intensity 0.06, active particles rose 11 -> 54; `setRainRate(null)` -> override null, rate 0 (day 1 seeded schedule dry; weather object reports day 1 morning mist, sequence mist/clear/rain). `__rsw.weather()` exists; `__rsw.sound` not exposed (audio unverified).
- Console/network: only error is `GET /models/base-house/base-house.glb` -> **404** on fresh load (stand-in house renders); `lastFrameError` null.
- HUD at 1000x700: `guide-hud` x210 y98 w380 h46 (text y107 h15, meta y123 h12), `use-btn` x700 y344 w88 h44, `rsw-map-btn` x724 y114 w64 h44 - no overlap observed.
- Not rechecked this loop: 800x482 layout overlap, pale fields, Risk Map interaction, highway far-plane ride, sound/weather layer audio, real phone/touch device.

### Top 3 issues

1. **Merged runtime features still lack real visual/audio/phone verification** - #28 highway ride, #30 layered sound + gathering weather audio, #29 rain visuals/dusk objective band, #27 visible placement signs/cars/aprons (only counts zero-rejected checked, visible=false at base), #24 compressed model captures. Headless desktop only; real phone/Safari checks remain required.
2. **Missing `models/base-house/base-house.glb` (404) still live on `a4cc444`** - every fresh load logs a 404 console error and fetches a missing asset; stand-in base house used.
3. **No open PRs / no follow-up owner queue** - consolidation merged all pending slices (save any later work as a fresh branch/PR); lingering 800x482 HUD overlap and pale fields from earlier loops were not rechecked in this 1000x700 pass.

### Status / stopping point

Loop 12 complete; no code files changed. QA log updated on `qa/third-agent` on top of `a4cc444`; pushed with a new QA PR (old #26 merged). Next loop: fetch latest base, confirm no regressions, verify merged features on the phone preview and track any new PRs.

## Loop 13 — 2026-12-22 — F0 truth baseline (docs and tests only)

- Local tree: `802f59b7` (`feat/rogersville-skate-world` merge commit, with the atmosphere S1–S8 and PR #391 cast) plus the docs PR #392 (`docs/design/GAME_FUN_PLAN.md`, `docs/evidence/fun_audit/`).
- Live GitHub Pages: `802f59b73ff13c4222c1307d6b072cd7d9289a8b` — Actions run "Deploy test build to GitHub Pages", conclusion `success`, created 2026-12-22T01:45:56Z (GitHub Actions API). Recorded in `docs/evidence/fun_audit/live_pages.json`; every smoke run prints it.
- Smoke suite (`tests/js/fun_smoke_test.mjs`, run by `tests/test_fun_smoke.py` under `python -m pytest tests`): **5 known FAIL, 1 PASS\* (cannot see the bug), 0 ERROR** in 0.1 s; `--selftest` **6 of 6 PASS** on fixed fixtures; `python -m pytest tests/test_fun_smoke.py -q` → **2 passed** in 0.25 s.
- Evidence for every route claim this loop: `docs/evidence/fun_audit/` screenshots + the state read-backs in `GAME_FUN_PLAN.md` §2.1. Runs were driven by `__rsw` hooks and teleports at 390×844 (`[RUN·hook]`). No natural-timing play, no touch HUD (mouse-pointer wrapper), no real iPhone.

### Smoke checks vs findings (`GAME_FUN_PLAN.md` §2.2)

| Check | Finding | Today | What proves it |
|---|---|---|---|
| `guide-home-target` | #1 guide sends the player to Lee St | FAIL — guide step "home" targets `lee-st-house` (2196, −2446), 2830 m straight line, plate "Step 3 of 12 · 2.8 km"; expected `turner-1205-white-house` (154, −683), 139 m | real `createGuidedStart()` run headless with the profile default site; `phone_step2_cache_390x844.png`, `phone_after_wake_base_390x844.png` |
| `objective-hidden-by-guide` | #2 story objective hidden while a story stage runs | FAIL — `guided_start.js` ships `body.guide-active #rsw-survival-hud .sh-objective{display:none !important;}` | CSS guard over the shipped styles; `phone_watcher_week_390x844.png`, `phone_street_fight_390x844.png` |
| `side-buttons-over-cards` | #6 build/map/kit over story cards | FAIL — arrival and letter overlays (0..390 × 0..844, z 5/6 inside HUD z 7) under Build (z 7 tie), Map and Kit (z 14) at x 334..380; dialogue card z 60 is clear | CSS boxes at 390×844; `phone_letter_390x844.png`, `phone_arrival_top_390x844.png` |
| `pill-over-needs` | #9 base pill over the health bar | FAIL — pill x 116..274, y 588..640 covers health + stamina rows (needs y 605..716) on the fine-pointer layout | CSS boxes at 390×844; `phone_sam_choice_390x844.png`, `phone_after_wake_base_390x844.png` |
| `late-use-no-choice` | #3 late arc consumes a Use with no choice | FAIL — `applyMidLateUse()` sets `read-notice`, `pike-play-along`, `read-bounty`, `tell-families` itself and passes `{ anywhere: true }`, with no late choice opener; module probe moves pike → bounty | source guard + real `advanceMidLateStory()` probe; `phone_death_day3_hazard_390x844.png` (state after) |
| `toast-clipped` | #10 toast clipped left ("ound 2 cloth") | PASS\* — cannot see the bug: "Found 2 cloth · Common" estimates 189 px in a 190.4 px content box (1.4 px margin, larger than the metric's error) | `phone_step2_cache_390x844.png`; needs a rendered-browser text measurement |

### Findings status, 2026-12-22 (all open unless noted)

- **OPEN #1** wrong home lot (check fails) · **OPEN #2** story plate hidden (check fails) · **OPEN #3** late arc auto-picks (check fails; PR #380 adds cards but is not merged and PIKE_SITE sits in a hazard, see #4) · **OPEN #4** PIKE_SITE (2180, −2650) inside `h_strip_1`/`h_strip_2` hazard — health 43 → 23 → 13 → 0, death card (`phone_death_day3_hazard_390x844.png`; `data/game/pois.json:104-110`, `mid_late_arcs.js:98`) · **OPEN #5** guns not in loot (6 pickups, all melee/tools; `weapons.pickupList()`) · **OPEN #6** side rail over cards (check fails) · **OPEN #7** letter card cut off (`phone_letter_390x844.png`) · **OPEN #8** council card hides choices 2, 3 and Walk away (`phone_council_dialogue_390x844.png`) · **OPEN #9** base pill over health + stamina (check fails) · **OPEN #10** toast clipped (check cannot see) · **OPEN #11–#16, #18, #19, #21, #22** as listed in `GAME_FUN_PLAN.md` §2.2 · **#17** camera at the town square gave a wall view after teleport — harness artifact possible, unverified · **#20** death card copy is clear — keep.
- No game code changed in this loop. The five failing checks are recorded in `tests/js/fun_smoke_known_failures.json`; pytest fails on a new failure or on a stale entry, so the list can only shrink.

### Status / stopping point

F0 shipped: wrapper + template + README in `docs/evidence/fun_audit/`, smoke suite in `tests/js/fun_smoke_test.mjs` + `tests/test_fun_smoke.py` + baseline JSON, live Pages record, stale harness pages marked as logic drawings. Next: F1 (first ten minutes) — fix #1, #2, #7, #10, #12, #22 and remove their check ids from the baseline in the same PR.

## Loop 14 — 2026-12-22 — F1 first ten minutes (game code + evidence)

- Branch: `f1-first-ten-minutes` off `f0-truth-baseline` (`dfbdb259`), PR into `feat/rogersville-skate-world`. Base `feat/rogersville-skate-world` head is still `802f59b7`; PR #392 (plan) and PR #393 (F0) were open and unmerged when this branch was cut, so the PR diff carries F0 until #393 merges.
- What changed in `web/`:
  - `guided_start.js`: `resolveSite()` prefers `turner-1205-white-house` (B2: the legacy `lee-st-house` base never resolves home); the claim step (`checkDone` idx 3) accepts only the 1205 claim; guide step order is now board, loot, home, claim, build, morning, car-tire, car-battery, car-fuel, car-install, church, strip (v3, with a v2→v3 step remap); the hide rule `body.guide-active .sh-objective{display:none}` is removed; while a story stage is active the panel switches to `guide-chip` (hint text only, no arrow, no step meta, no distance) and the world marker is hidden; chip sits top-right under the rail (190..380 × 316..355).
  - `game.js`: objective authority — while a story stage is active `storyPlateLine()` (early story objective + its own distance, or the mid/late objective) wins over the guide plate; the guide is only a chip then; `homeBarricaded()` feeds the story tick; the frame loop passes `cardHold = storyCardOpen()` so arrival/letter cards pause the whole simulation (day clock, needs, timers).
  - `story_state.js`: `help1` fires when `ctx.barricaded` is true, with `progress >= 0.75` as the fail-forward fallback (old rule: `progress >= 0.5`).
  - `survival_hud.js`: `#rsw-survival-hud.sh-card-on { z-index: 70 }` lifts the HUD (and its arrival/letter overlays) above the side rail; arrival body scrolls with actions pinned; the letter call block moved inside the scrolling letter body so the close button stays pinned.
  - `base_build.js`: `#bb-action` bottom 204 → 252 px, `#bb-repair-all` 272 → 312 px (clear of the needs bars).
  - `index.html`: phone `#toast` max-width 56vw/224 → 76vw/300 px, 18 px side padding, wraps, corner clip ≤ 14 px.
- Evidence: `docs/evidence/fun_f1/` — `playtest_f1.md`, `playtest_state.json`, `README.md`, screenshots `s00_start` … `s10_letter_long_call`. Real run on the local build at 390×844 from a fresh profile (`localStorage` cleared, no state hooks; real taps and key events, steering script because the cloud browser renders at ~1–2 fps).
- Run result: arrival 0:00 → letter 0:49–2:45 (clock held at 06:00) → board 3:11 → first cache 4:45 → 1205 lot 8:44, claim pill tapped 9:20 → build panel → Barricade 10:30 → Done 11:21 → `help1` radio call 11:25, story plate "Broken “help” — outskirts. Ride out or wait" with the guide as "Hint: Stay alive until dawn" chip (0 overlaps). Wall clock is inflated by the ~0.1× sim speed and tool-call latency; sim time for the same steps is ~25 s of riding.
- Smoke suite: `node tests/js/fun_smoke_test.mjs` → **5 PASS, 1 FAIL** (`late-use-no-choice`), 0 ERROR; `--selftest` → 6/6. `tests/js/fun_smoke_known_failures.json` now lists only `late-use-no-choice`; `cannot_see` is empty; fixed ids recorded under `fixed_in_f1`.
- Tests: `python3 -m pytest tests -q` → **188 passed, 1 skipped** (same count as F0). Updated for the new rules: `car_parts_guide_test.mjs` (v3 order, v1/v2/v3 migration, chip text no distance), `story_slice1_test.mjs`, `story_slice2_test.mjs`, `story_slice2_walker` via `story_state.js`, `story_state_test.mjs`, `vertical_slice_test.mjs` (help1 now needs `barricaded: true` or progress 0.75).
- Open: `late-use-no-choice` (finding #3, mid/late arcs) — not F1. Real iPhone check still needed for touch HUD, safe areas and frame rate. Question for Jesce: on a fresh profile the 1205 lot pill reads "Move base here — Archives your current lot" because the legacy `lee-st-house` base is treated as claimed; hint text now says "Tap the gold lot button". If he wants a literal "Claim this lot", drop the layout fallback for the legacy default in `web/base_build.js` `inferClaim`.

## Loop 15 — 2026-12-22 — F1 follow-up: rebase on 3a13509a + B2 claim fix (PR #394)

- Base moved: PR #392 (plan) and PR #393 (F0 smoke suite) merged; `feat/rogersville-skate-world` is now `3a13509a`. Branch `f1-first-ten-minutes` rebased cleanly onto `3a13509a`; F0 files are no longer in the PR diff (range `3a13509a..HEAD`).
- B2 (Jesce): 1205 is the only home lot; a fresh player must claim it.
  - Root cause found in the browser proof: the pill stayed "Move base here — Archives your current lot" on a fresh profile even after dropping the layout fallback, because `profileStorageShim` in `web/game.js` returned `survivalProfile.base.siteId` for `rsw.base.claim.v1` — the legacy default `lee-st-house` base always read as a saved claim.
  - `web/survival_save.js`: `base.claimSiteId` (null on a fresh profile); `normalizeProfile` keeps it; `migrateLegacy` maps an old claim record to it, and keeps Lee St only for an old save that really built there (pieces or hearth) or sat on another lot; new `claimRecordFromProfile(profile)`.
  - `web/game.js`: shim `rsw.base.claim.v1` getItem uses `claimRecordFromProfile`, setItem writes `claimSiteId` + `siteId`.
  - `web/base_build.js`: `inferClaim` layout fallback ignores the legacy Lee St base unless the layout has player build (`pieces.length > 0` or truthy `hearth`); a saved claim always wins; any other lot still counts. Exports `LEGACY_DEFAULT_SITE_ID`, `layoutHasPlayerBuild`, `inferClaim`.
  - `web/guided_start.js`: claim chip "Tap Claim this lot"; hint "…Tap the gold lot button: Claim this lot (or Move base here if you still have the old lot)."
  - Tests: `tests/js/base_claim_test.mjs` (26 checks: fresh empty Lee St layout = no claim, old Lee St built save kept, claim store wins, 1205 round trip, shipped shim source does not turn `siteId` into a claim) + `tests/test_base_claim.py` wrapper.
- Proof (fresh profile, 390×844, touch HUD mounted, `localStorage` cleared, real key events + steering script): 1205 lot at t=402 s (clock 06:46, route 159 m) → pill `mode=claim` "Claim this lot / 1205 Turner Lindsey white house — build your base here" at [97,518,292,592], hit test at the centre returns `#bb-action-sub` inside the pill (`docs/evidence/fun_f1/s12_claim_pill.png`); one tap → guide step 4 "Barricade the front door", clock 06:54, base site 1205, profile `siteId = claimSiteId = 'turner-1205-white-house'`, build panel open with `Barricade` (`s13_claim_done_panel.png`). Sim time 54 s.
- Loader note: the browser tab held a cached old `/web/survival_save.js` (python http.server sends no Cache-Control) which broke the new `game.js` import; the run used a cache-busted copy of `index.html` at `/_b2_probe/index.html` (symlinks to the same files, same origin, same wrapper). The probe folder was deleted and is not committed.
- Checks after the fix: `node tests/js/base_claim_test.mjs` → `base_claim PASS (26 checks)`; `python3 -m pytest tests -q` → **189 passed, 1 skipped**; `node tests/js/fun_smoke_test.mjs` → **5 pass, 1 fail** (`late-use-no-choice`, only live known failure), exit 1; `--selftest` → **6/6**, exit 0.
- Open: `late-use-no-choice` (not F1). Real iPhone check still needed for touch HUD, safe areas, frame rate. No merge; PR #394 stays open.

## Loop 16 — 2026-12-22 — F2 mission framework (PR off `f1-first-ten-minutes`)

- Branch: `f2-mission-framework` off `f1-first-ten-minutes` (`4a81d720`); PR base `f1-first-ten-minutes`, retargets to `feat/rogersville-skate-world` when F1 merges. No merge, no force push.
- What changed:
  - `data/game/missions.json` (new): one Mission shape `{id, beat, ask, signal, steps[], failForward[], reward{material, capability, story}, next}` for E1–E8, M1–M6, L1–L6 (20 missions). E1 `plate:false` (guide owns the plate during arrival); every other early beat `plate:true`. Chits keep the word "chits" (D11).
  - `web/missions.js` (new, pure): `missionHud()` — the single plate writer (ask + one step + true distance); `pickStep()` swaps to the fail-forward note when a contact is dead, hostile or missing; `completeMission()` grants chits, items, recipes and trust in one call and is idempotent (no double pay on reload); `addLedger()` / `choiceLedgerText()`; `journalModel()` (active ask, last 3 beats, ledger newest first).
  - `web/story_state.js`: `missionsDone`, `ledger`, `rewardLog` on the story state with normalizers (old saves default to empty lists).
  - `web/survival_hud.js`: completion card (`#sh-mission`: kicker, title, one line, reward chips with icons + counts, UNLOCKED capability, NEXT ask, Later + Continue pinned at 52 px, body scrolls, same overlay pattern as the arrival/letter cards); `setObjective(text, sub)` two-line plate; `isRadioCardOpen()`.
  - `web/journal_ui.js` (new): phone journal sheet (`#rsw-journal`) — NOW, LAST BEATS (≤3), WHAT I CHOSE; body scrolls, close pinned in the footer inside the safe area, Escape closes, aria dialog. Opened from Pause (`#journal-btn` in `index.html`) or the risk map header (`#rm-journal-btn`).
  - `web/game.js`: loads `missions.json`; `storyPlateLine()` reads `missionHudNow()` with the `plate` gate and keeps the F1 fallback when no mission exists; `updateSurvivalHud()` writes `mh.ask` / `mh.stepText`; `missionOnTransition()` completes the mission when a stage leaves its active mission (radio card first, then the completion card; completion card waits for any other card, dialogue, panel or overlay); ledger entries on the Nathan radio choice, NPC dialogue choices and the hunter-beat choice; `fallback-lead` / `fallback-note` ledger lines; fail-forward ledger for a gone contact on completion. `__rsw` probes: `missionHud`, `missions`, `journalModel`, `openJournal`, `journalOpen`, `closeJournal`, `pendingMissionCard`.
- Data rule fix found by the new tests: fail-forward `signal`/`ask` entries named people (M4 "Sam’s scratch-map", L2 "even if Della is gone") or had no matching step contact (M1, M2, M5, L1) — fixed in `missions.json`; the guard test stays.
- Evidence: `docs/evidence/fun_f2/` — `playtest_f2.md`, `playtest_state.json`, `README.md`, 30 screenshots at 390×844. Fresh profile run A (hunter-dead path): E1–E4 cards, plates, journals; contacts killed through `__rsw.commitCrime({kind:'kill'})` for the fail-forward run (E6 transmitter notes + chalkboard, E7 council notice); reload state dump shows wallet `chits 15`, learned 4 recipes, trust `nathan 1, della 1, council 1, hunter 0`, `missionsDone` 6, `ledger` 4 lines, `rewardLog` 6 rows, identical to `rsw.survival.v2` in `localStorage`; journal after reload scrolls 907/726 with close at [32,779,358,831]. Fresh profile run B (caught path): E1–E5 walked, hunter dialogue choices tapped for real, E5 card `One week` with trust hunter −1; ledger `I asked the hunter: “Who sent you?”`, `I beat the hunter until he talked.` Not natural in the cloud browser (~0.3–1 fps): ticks via `__rsw.stepGame(0.05)`, placement via `__rsw.setPlayerPos` / `__rsw.debugSlice.teleport`, one E3 stage rewind via `__rsw.debugSlice.setStory` (documented).
- Checks: `node tests/js/missions_test.mjs` → `missions PASS (25 checks)`; `node tests/js/fun_smoke_test.mjs` → **10 passed, 1 failed** (`late-use-no-choice`, the only known failure); `--selftest` OK; `python3 -m pytest tests -q` → **190 passed, 1 skipped**.
- Open / Jesce calls: reward amounts per beat and whether E1 should pay chits (E1 currently pays 2 chits + 4 wood for the lot and stash); whether E5 should be skippable on the hunter-dead path (today it is: the week note goes straight to E6); whether the fail-forward ledger wording in the player's voice ("Nathan was gone. I read…") is right for the Bible; radio card objective line still sits under the guide hint chip (F1 layout, unchanged).

## Loop 17 — 2026-12-22 — F3 early arc mission pass (E1–E8)

- Branch: `f3-early-arc` off `f2-mission-framework` (`756e27d9`); PR base `f2-mission-framework`, retargets to `f1-first-ten-minutes`, then `feat/rogersville-skate-world`, as those land. No merge, no push to feat/rogersville-skate-world.
- Skills: `level-design` (trap, escort road and square layout/gating), `audio-design` (radio voice, squelch, watcher hum), `pstack-agent-direction` (plan, report, evidence). What each changed: level-design → clearing-edge Hallow turn rule (near + loud only), hide-spot ring, escort-road patrol with a readable cone that only slows the escort; audio-design → short squelch tail + quiet recorded murmur under the static for "help", low steady recorded loop for the watcher hum (no synth oscillators: the engine's no-synth rule stays); pstack-agent-direction → beat-by-beat plan, state dump per beat, browser-vs-test split, honest fail-forward run.
- What changed:
  - `web/early_scenes.js` (new, pure): `radioLog`/`radioLockedLine` (E2 locked Day 3 line), `edgeHallowTurns`/`EDGE_SIGN`/`EDGE_BAIT_NOTE` (E3), `ESCORT_ROAD`/`patrolPose`/`patrolSpots`/`HIDE_SPOT` (E4), `hunterHitLine`/`e5DeadStep` (E5), `watcherLeaves`/`nathanRadioOpen` (E6), `hollowHud`/`TOWN_FOLK`/`repairCost` (E7), `yardBuildNext`/`homeLitFromPieces` (E8).
  - `data/game/missions.json`: E4 stages `trap, hunter-coming, caught`; E5 stages `town, silent, hunter-dead, hunter-escaped` with steps `slate` (not-fallback-lead) and `note` (fallback-lead); E5 ask "Get the hunter's warning"; E5 dead/escaped outcome lines; E8 steps `barricade` → `light` → `make-home` with flags `lit`, `fallbackLead`. `web/missions.js`: `whenTrue` cases `not-lit`, `fallback-lead`, `not-fallback-lead`.
  - `web/story_state.js`: `nathanRadioCondition` / `maybeOfferNathanContact` opens by condition (sedan OR week onward), `HUNTER_HIT_LINES` and three-hit `hunter-beat` dialogue (each hit gets a line, third breaks), `applyNpcDialogue` returns per-hit reply.
  - `web/game_audio.js`: `playRadioVoice` (squelch tail + quiet low murmur under the static), `startWatcherHum`/`stopWatcherHum` (recorded loop, fade out). Recorded audio only.
  - `web/survival_hud.js` + `index.html`: letter sheet radio log (`#sh-letter-log`, locked/live/heard rows), hollow chip (`#sh-hollow` + `api.setHollow`), Build button highlight style (`#build-btn.sh-hint-pulse`), story panel radio lines.
  - `web/game.js`: E2 quiet voice on the help cards/replays + locked Day 3 line in the letter sheet and story panel; E3 clearing-edge Hallow + Shepherd sign + bait-radio note props and read actions; E4 hide-spot ring, hunter flashlight cone, escort-road patrol with light cone (hunter holds still while the cone is on Eli, no fail state); E5 per-hit dialogue replies, E5 dead/escaped outcome token; E6 watcher stays until dawn/next day, hum start/stop, condition-based Nathan radio; E7 townsfolk with health, hollow/town HUD updates, repair costs 2 parts + 1 wood through `canAfford`/`payCost`, named council kept; E8 yard build directives and once-only Build highlight; `__rsw.radioLog` and `__rsw.earlyScenes` probes.
  - Tests: `tests/js/f3_early_arc_test.mjs` (13 checks) + `tests/test_f3_early_arc.py`; four smoke checks `f3-every-beat-ask-one-step`, `f3-e5-never-skips`, `f3-one-reward-per-beat`, `f3-no-second-plate`; three F2 story tests updated for the three-hit hunter dialogue (`story_state_test.mjs`, `vertical_slice_test.mjs`, `story_slice2_test.mjs`).
- Evidence: `docs/evidence/fun_f3/` — `playtest_f3.md`, `playtest_state.json`, `README.md`, 44 screenshots at 390×844. Run A: fresh profile, caught path E1→E8 with 2+ shots per beat, per-beat state dump (mission id, reward row, ledger line), E8 built via real Build panel taps (claim, Barricade, Campfire tile + Place) and journal at `early-done`. Fail-forward run: hunter killed (E5 dead-hunter step: slate → note at 1205 → week, E5 not skipped), five contacts dead (transmitter notes, chalkboard job, council notice fallbacks), no cache opened. Audio, patrol cone detection, edge-Hallow turn rule, per-hit toast lines and the E5 dead/escaped card lines are proven by test only (listed in `playtest_f3.md`).
- Checks: `node tests/js/missions_test.mjs` → `missions PASS (25 checks)`; `node tests/js/f3_early_arc_test.mjs` → `f3 PASS (13 checks)`; `node tests/js/fun_smoke_test.mjs` → 14 passed, 1 failed (`late-use-no-choice`, the only known failure); `--selftest` OK (15 passed); `python3 -m pytest tests -q` → 191 passed, 1 skipped.
- Known issues: no new known failures. F1 guide hint chip can overlay the right end of the non-modal radio card line (unchanged).
- Open / Jesce calls: E5 dead/escaped card line wording; three-tap hunter-beat dialogue pace; new first-person fail-forward tone lines; E8 claim staying in the Build panel rather than in the step text.

## Loop 18 — 2026-12-22 — F4a combat feel and enemies

- Branch: `f4-combat-feel` off `f3-early-arc` (`173405c9`); PR base `f3-early-arc`, retargets through the stack as F1, F2 and F3 land. No merge, no push to feat/rogersville-skate-world.
- Skills: `game-feel` (melee hit-stop/shake at 2× phone scale, swing arc line, wind-up hold, knockback/stagger/fall/down timers), `game-ui-ux` (reticle + soft aim lock, Reload orb on touch, empty-fire reload, edge flash, health number, DOWN readout), `pstack-agent-direction` (plan, evidence, report). What each changed is in the PR body and `docs/evidence/fun_f4/playtest_f4.md`.
- What changed:
  - `web/combat_f4.js` (new, pure): `PHONE_FEEL` (windupSec 0.45, downSec 2.0, staggerSec 0.65, fallSec 0.25, downStaySec 0.9, knockbackScale 1.2, heavyKnockback 4.5, heavyImpact 1.05, edgeFlashMs 420, aimLockConeDeg 25, aimLockRangeM 14, aimTurnRate 2.6), `ENEMY_KINDS` (hallow / raider / shepherd: hp, speed, behaviour, cue, existing model), `aimLock`, `aimTurn`, `edgeFlash`, `hitBearing`, `downState`, `reloadButton`, `hitWeight`, `windupTell`, `kindCue`, `swingArcCue`, `createDrillFight`.
  - `web/weapons.js`: melee feel numbers only (hitStop 0.03–0.095, shake 0.16–0.52 for the tools; `HIT_FEEL.maxHitStop` 0.08 → 0.11, `maxTraumaAdd` 0.62 → 0.72); gun defs byte-identical and pinned by test; `rsw-swing-arc` line cue; `swingArc()` and `isReloading()`.
  - `web/game.js`: `hurtPlayer(amount, sx, sy)` single damage path (dodge/block through `incomingDamage`, edge flash, 2 s down state then `finishRun('death')`, sim held while down, readout cleared on the card); F4 drill + story figures with rust wind-up tell ring and fall; hooks in `weaponMeleeStrike` / `weaponGunShot` / `weaponNearestTarget`; gun lock + reticle projection; `window.__rsw.f4 = { start, clear, state, hurt }`.
  - `web/survival_hud.js`: F4a CSS block (muted rust/cream, no pure black or white), `#rsw-hit-edge`, `#rsw-down`, `#rsw-reticle`, `api.hitEdge/setDown/setReticle/hideReticle`, health number in the needs row.
  - `web/touch_hud.js`, `index.html`: reload finding — `#rsw-reload` was hidden by `display:none` under `body.rsw-touch.survival-mode` in BOTH files (the plan named only `touch_hud.js`); rule removed in both, `.rsw-empty` state, label `…` while reloading, a fire tap on an empty gun reloads.
  - Tests: `tests/js/f4_combat_test.mjs` (15 checks) + `tests/test_f4_combat.py`; four smoke checks `f4-windup-before-damage`, `f4-dodge-iframes`, `f4-one-reward-path`, `f4-reload-on-touch`.
- Evidence: `docs/evidence/fun_f4/` — `playtest_f4.md`, `playtest_state.json`, `README.md`, `input_latency.md`, `tester_notes.md`, 22 screenshots at 390×844: 9 for the 1/2/3 Hallow fights, 6 for the raider gun run incl. reticle+lock and reload on touch, 3 Shepherd, 4 damage feedback.
- Checks: `node tests/js/f4_combat_test.mjs` → `f4 PASS (15 checks)`; `node tests/js/fun_smoke_test.mjs` → 18 passed, 1 failed (`late-use-no-choice`, the only known failure); `--selftest` OK (19 passed); `python3 -m pytest tests -q` → 192 passed, 1 skipped.
- Known issues: no new known failures. Reload completes but refills nothing — no reserve ammo exists and pickups merge into the magazine (pinned by `weapons_test`); fixing that is an ammo rule, left for jesce. F1 hint chip can overlay the reticle (unchanged).
- Open / Jesce calls: reload refill rule (reserve vs capped magazine); guns in the loot table and the three enemy kinds hooked into normal spawns (F4b); tuning sanity on wind-up 0.45 s, heavy-hit thresholds, stagger 0.65 s, down 2.0 s, aim cone 25° / 14 m.

## Loop 19 — F5 loot, haul and economy (branch f5-loot-economy off f4-combat-feel 5ed674fe)

- Branch: `f5-loot-economy` off `f4-combat-feel` (`5ed674fe`); PR base `f4-combat-feel`, retargets through the stack as F1–F4 land. No merge, no push to feat/rogersville-skate-world.
- Skills: `game-ui-ux` (haul panel next to the clock: carried count, at-risk line with a rust dot, 1.8 s `BANKED +n` flash; prompt tell row `TIER R m · find …`; price shown at the spend: `Upgrade pack · 8 chits`, `Ammo (×8) — 6 chits`), `gamedev-craft-loot` (tier table and drop expectation drawn from the real tables, simulation before any tuning), `pstack-agent-direction` (plan, evidence list, this report).
- What changed:
  - `web/haul_f5.js` (new, pure): noise tiers (quiet sage 10 m, loud 0xC9A46A 15 m, very loud rust 18 m), `placeTier/placeTell/findHint`, `expectedLoot` from the real tables, `haulAtRisk` (`HAUL n · AT RISK n`), `bankedFlash` (`BANKED +n`), `priceText`, `packUpgradeCost`, `ammoRow` (Ammo, 6 chits, 8 rounds).
  - `web/weapons.js`: reserve ammo — pickups and bought ammo go to `slot.reserve`, `reload()` refuses with an empty reserve, new `addReserve`, ammo badge shows magazine + reserve. Gun defs untouched.
  - `web/game.js`: `CHIT_SHOP` ammo row first (6 chits → 8 rounds to reserve), pack upgrade charges `PACK_CHITS` (8 / 14 / 22) on top of resources and shows the chit price, stash deposit fires the banked flash, HUD gets haul risk, scavenge gets `placeTell`.
  - `web/scavenge.js`: noise ring on the ground around the prompt node (radius by tier, tier colour), prompt shows tier, radius and the find hint from `DEFAULT_TABLES`.
  - `web/survival_hud.js`: `#sh-haul-risk`, `#sh-haul-bank` (wraps at 390 px, clear of story plate and health bar).
  - Tests: `tests/js/f5_loot_economy_test.mjs` (12 checks), `tests/test_f5_loot_economy.py`, `tests/js/weapons_test.mjs` updated for reserve, smoke checks `f5-haul-at-risk`, `f5-price-where-spent`, `f5-reload-from-reserve`, `f5-no-gun-in-loot`.
- Simulation: `scripts/sim_loot_tables.mjs` → `docs/evidence/fun_f5/loot_simulation.{txt,json,md}`. Per looting hour, day 1 / 3 / 7: wood 4.94 / 6.41 / 8.23, metal 5.15 / 6.82 / 8.57, cloth 3.80 / 4.85 / 6.40, parts 1.81 / 2.36 / 3.14, chits (sell value) 42.04 / 57.84 / 71.11, ammo 0. Day-1 door + campfire affordability: 100% with starting kit; loot-only 1 h 18.2%; 95.3% by 4 h. No drop count, price or pity changed.
- Evidence: `docs/evidence/fun_f5/` — `playtest_f5.md`, `playtest_state.json`, `README.md`, 8 screenshots at 390×844. Seen in browser: quiet container/shed and very loud store tells with rings, haul panel at risk, home cupboard, stash deposit with `BANKED +13`, stash and campfire placed and charged on a fresh save. Test-only: loud (house interior behind locked door), door/workbench placement (floor-edge / blueprint-locked in the probe), pack-upgrade prompt, ammo buy + reload, audio.
- Checks: `python3 -m pytest tests -q` → 193 passed, 1 skipped; `node tests/js/fun_smoke_test.mjs` → 22 passed, 1 failed (`late-use-no-choice`, the only known failure); `--selftest` OK; `node tests/js/f5_loot_economy_test.mjs` → f5 PASS (12 checks).
- Known issues: no new known failures. Observation outside F5 scope: coarse-pointer boot (`PHONE_BOOT = COARSE_POINTER`) skips `loadGroundGrid()`, so base placement answers `no-ground`; seen in the probe before removing the coarse-pointer override — not changed.
- Open / Jesce calls: guns in the loot table (still open, nothing moved); ammo row price 6 chits for 8 rounds; pack chit prices 8 / 14 / 22; toll (`TOLL_COST = 4`) not yet shown in the toll choice label; phone no-ground on base placement.

## Loop 20 — F6 base building and holding the yard (branch f6-base-yard off f5-loot-economy d6f671ee)

- Branch: `f6-base-yard` off `f5-loot-economy` (`d6f671ee`); PR base `f5-loot-economy`, retargets through the stack as F1–F5 land. No merge, no push to feat/rogersville-skate-world.
- Skills: `game-ui-ux` (phone palette: 46 px targets, role line per tile and selected-piece description above the fold, yard status line, pause-panel move-base pill, toll price in the choice label), `level-design` (first-build two-step order barricade → light, yard status reporting fences/lights/door condition, raid pathing into the yard at fence and barricade), `pstack-agent-direction` (plan, evidence list, this report).
- P1 root fix: coarse-pointer boot (`PHONE_BOOT = COARSE_POINTER`) skips `loadGroundGrid()`, so `sampleGroundGrid` returned NaN and every base placement answered `no-ground`. `web/base_f6.js` `baseGroundAt({grid, fallback})` uses the grid when present, else the drawn ground the player stands on (`worldGroundHeight`); `game.js` wires it as `baseGroundSample` and kicks `loadGroundGrid()` once. Seen in the browser at 390×844 with a faked coarse pointer: campfire and 6 fences + gate placed on the 1205 lot, no `no-ground`.
- What changed:
  - `web/base_f6.js` (new, pure): piece roles (Door slows them, Fence stops them, Light they fear it, Beacon draws them, Stash keeps your haul safe), phone ground sampler, yard status line + door condition, dawn damage summary line, repair pill text, E8/E1 build hint step, move-base option.
  - `web/base_build.js`: role line on every tile (`span.bb-role`) + selected-piece role line `#bb-role`; role/status moved above the house box; `#bb-undo` 46 px, tabs 46 px, openings 46 px, arrow row `repeat(4,46px)`; on-screen "Move base here" pill removed; `getMoveOption()` / `moveBaseHere()`; repair pill names a single rubble piece (`Repair Fence · rubble`).
  - `web/game.js`: `baseGroundSample` wiring (P1), `baseBuildUi.playerAtClaimedLot()` for the yard line, `buildHintStep` two-step hint (one pulse per step), pause-panel move-base button sync, single-piece label/rubble in `baseRepairAllInfo`, toll choice label, `hud.setYard`.
  - `web/survival_hud.js`: `#sh-yard` line under the haul panel (hidden when empty).
  - `index.html`: `<button id="move-base-btn" hidden>` in the pause panel.
  - `web/night_raid.js`: dawn report leads with `Damaged: …` summary from `damageSummaryLine`.
  - `web/mid_late_arcs.js`: `tollChoiceLabel` (`Pay the toll — 4 chits` / `Run the roadblock — toll 4 chits`), objective `pay 4 chits`.
  - Tests: `tests/js/f6_base_yard_test.mjs` (70 checks) + `tests/test_f6_base_yard.py`; smoke checks `f6-phone-place`, `f6-roles-in-palette`, `f6-yard-status`, `f6-move-base-pause`, `f6-repair-loop`, `f6-toll-label`, `f6-palette-targets` (30 checks: 29 pass, 1 known fail `late-use-no-choice`).
- Evidence: `docs/evidence/fun_f6/` — `playtest_f6.md`, `playtest_state.json`, `recheck_after_fix.json`, `README.md`, 8 shots at 390×844. Seen in browser: P1 coarse-boot placement (campfire, 6 fences, gate), palette boxes/roles (panel 378×400, Done 64×46, Undo 64×46, status above fold), yard line `YARD · 6 fences · 1 light · door open` on the lot and empty off it, rubble repair pill `Repair Fence · rubble 2 wood + 1 metal` → hp 0→80 and wallet −2 wood −1 metal, night-4 raid stopping at the fence (raider attacking at 0.5 m outside; fence 18→15→12), dawn report lines with `Damaged: Fence 12/80`. Test-only: barricade raid stop (raid ended before hitting the barricade, CDP dropped), pause move-base button in the browser, toll label, E8 two-step pulse, rendered dawn card, audio.
- Bug found in browser and fixed: yard line read `base.playerAtClaimedLot` (undefined) → now `baseBuildUi.playerAtClaimedLot`; re-checked in browser after the fix.
- Checks: `python3 -m pytest tests -q` → 194 passed, 1 skipped; `node tests/js/fun_smoke_test.mjs` → 29 passed, 1 failed (`late-use-no-choice`, the only known failure); `--selftest` OK; `node tests/js/f6_base_yard_test.mjs` → f6 PASS (70 checks).
- Open / Jesce calls: barricade piece is blueprint-gated like fences (a real pickup); the probe used `grantResources` top-ups for the full yard (charges themselves real); toll label chosen wording (`Pay the toll — 4 chits`); phone boot still skips the 12 MB grid at start and now loads it lazily on first build check.

## Loop 21 — F7 nights, raids and the ten days (branch f7-nights-ten-days off f6-base-yard 52884af1)

- Branch: `f7-nights-ten-days` off `f6-base-yard` (`52884af1`); PR base `f6-base-yard`, retargets through the stack as F1–F6 land. No merge, no push to feat/rogersville-skate-world.
- Skills: `level-design` (night ramp as one table, night-1 Hallow bump scene, Shepherd deadline night, three enemy kinds in normal spawns), `game-ui-ux` (dusk warning naming one action, three-line dawn report + banked line, day-10 homestead card, raid front-line HUD), `game-feel` (arrival cue from recorded buffers, readable front line, breach → rubble → one-tap repair, kills counted), `pstack-agent-direction` (plan, evidence, report).
- Story calls taken (plan defaults): D1 night 1 = one slow Hallow that bumps the barricade and leaves; D2 day 10 = `DAY 10 · HOMESTEAD` card at dawn (once, flag `flags.homesteadCard`), then free roam with the night table held; no game over from the deadline; story ending stays L6.
- What changed:
  - `web/f7_nights.js` (new, pure): `nightKindFor` (Hallow nights 1–3, raider 4–9, Shepherd on the deadline night), `nightSpawnPlan`, `goldenWarning`/`duskWarning` (one action: barricade the front door, else light the yard, else stay in), `dawnReportLines` (Held / Damaged or Broke / Cost, + Banked), `homesteadCard`, `SHEPHERD_NIGHT_LINE`.
  - `web/night_ramp.js`: night 1 row is `one slow Hallow` (raidCount 1, event `hallow-bump`; passive actor, 2 bumps, leaves); dusk/evening lines name the Shepherd night on the deadline night.
  - `web/night_raid.js`: kind-aware actors (Hallow model, Shepherd model, raider), passive actors do not hunt the player, `maxHits` leave, Shepherd `leaveIfLit` (rides off when the yard is lit), `killsCount` in `hurtAt`, `state()` and the report, `dawnReportLines` in `finalizeReport`, `kind` on state actors.
  - `web/game.js`: `deadlineNightNow()` (weekExpiredDay / hunterDeadline), night spawn plan for the three kinds, `week-expired` opens a `SHEPHERDS RIDE THE RIDGE` card (never game over), `showHomesteadCard()` at dawn day ≥ 10, banked line for the dawn report, `__rsw` hooks for the evidence run (`raidEvent('hallow'|'shepherd'|'raider'|'night', day)`, `armShepherdNight`, `showHomestead`, `setDayProgress`, `duskWarning`, `deadlineNight`, `homestead`, `bankLine`).
  - `web/siege.js`: `normalizeReport` carries `kills`.
  - Docs: stale day-length notes fixed to 600/660/720/780/840 (`STORY_PLOT_DIAGRAM.md`, `FUN_CORE.md`, `AUDIENCE_HOOKS.md`, `BIBLE_GAMEPLAY_PLAN.md`), D2 note added, old night-10 finale wording removed.
  - Tests: `tests/js/f7_nights_test.mjs` (93 checks) + `tests/test_f7_nights.py`; smoke checks `f7-night1-hallow`, `f7-deadline-shepherd`, `f7-dawn-three-lines`, `f7-homestead-day10`, `f7-day-lengths`, `f7-barricade-stops` (behaviour: raiders stop outside barricade and fence, hp drops); updated `night_ramp_test.mjs` (night 1 is the bump scene), `weapons_test.mjs` + `test_weapons.py` (new `Held:` wording), `f6_base_yard_test.mjs` (F7 report feed).
- Evidence: `docs/evidence/fun_f7/` — `playtest_f7.md`, `playtest_state.json`, `_hooks.md`, `README.md`, 11 shots at 390×844. Seen in browser (coarse-boot probe): night 1 Hallow stopped outside the barricade (45→39 hp, 2 bumps, left on its own, report held / `Damaged: Barricade 39/45` / `Cost: 6 hp off 1 piece, nothing stolen.`, `Banked: 7 wood · 2 metal · 6 cloth.`); night 4 raider stopped at the barricade, broke it (39→0), `breached`, report `Held: no — the Barricade broke.`; repair pill `Repair Barricade · rubble 1 wood + 1 metal` → 0→45 hp, wallet −1 wood −1 metal; night 10 Shepherd armed, dusk `Dusk — Shepherds ride the ridge tonight…`, actors `shepherd` at the front door 100→88; homestead card `DAY 10 · HOMESTEAD` on screen, flag true once, `mode: play` after. Test-only: live HUD dusk plate on nights 1/3 (read via `duskWarning` hook), rendered dawn-report card, night-3 silhouette figure, player kill count in a raid (`kills: 0` recorded), Shepherd `leaveIfLit` (Shepherd kept hitting the house front door with the campfire lit — observed), fence stop in browser (F6 evidence + `f7-barricade-stops` test), arrival sound, audio.
- Checks: `python3 -m pytest tests -q` → 195 passed, 1 skipped; `node tests/js/fun_smoke_test.mjs` → 35 passed, 1 failed (`late-use-no-choice`, the only known failure); `--selftest` OK; `node tests/js/f7_nights_test.mjs` → f7 PASS (93 checks).
- Open / Jesce calls: D1/D2 taken as defaults and can be overridden; Shepherd `leaveIfLit` did not trigger on the house front door path in the browser (follow-up); night-3 silhouette beat not surfaced on the live HUD in this run.

### Loop 21 fix pass (P1, same branch / PR #406)

- **Shepherd `leaveIfLit` (root cause + fix):** the light check sat at the tail of `hitBarrier` after `opts.applyDamage`, so the first hit landed before the check (and a destroyed-piece early return skipped it). Now ONE light check runs at the top of `hitBarrier`, before any damage, on the single hit path for base pieces and house openings. Browser proof at 390×844: campfire lit (60 hp), Shepherd at the house front door (target `door`, 70/100), banner `The Shepherd sees the firelight at 1205 and rides off.`, actors `leaving`, door 70/100 → 70/100 (0 damage). Shots `f7_fix_shepherd_lit_at_house_door.png`, `f7_fix_shepherd_lit_rides_off.png`. Headless: lit yard leaves before any hit (barricade/door untouched), unlit yard still hits (`f7_nights_test.mjs`).
- **Night-3 silhouette on the live HUD:** the beat now also lands as a HUD card (`NIGHT 3 · 1205`, `NIGHT3_EVENT_LINE`) next to the toast and banner. Browser proof: `.sh-intro.sh-on` on screen at 390×844 with `The radio spits static. Something is standing outside the front door — still, watching. It does not knock.` Shot `f7_fix_night3_hud_line.png`.
- **Live raid kill counted:** no code change needed (`killsCount` already in `hurtAt`, `state()` and the report). Browser proof: day 4 raider raid, real `playerSwing()` hits 65 → 31 → 0, `state().kills === 1`, report `reason: 'slain', kills: 1`, lines `Held: you drove the raiders off — 1 down.` / `Broke: nothing.` / `Cost: nothing stolen.`; the live dawn card was read in the DOM (`DAY 5 · DAWN REPORT … Held: you drove the raiders off — 1 down. … Banked: 6 wood · 2 metal · 8 cloth · 1 junk.`) but its PNG was not caught (6 s card, slow browser).
- Evidence: `docs/evidence/fun_f7/fix_pass_f7.md`, `fix_pass_state.json`, shots `f7_fix_shepherd_lit_at_house_door.png`, `f7_fix_shepherd_lit_rides_off.png`, `f7_fix_night3_hud_line.png`. Not seen in browser: unlit-yard Shepherd control (headless test), arrival sound, fence stop.
- Checks: pytest 195 passed, 1 skipped; smoke 36 checks: 35 passed, 1 failed (`late-use-no-choice`, only known failure); `--selftest` OK; `f7_nights_test.mjs` → f7 PASS (100 checks). Updated on purpose: f7 test lit-yard expectation (Shepherd leaves before any hit), smoke `f7-deadline-shepherd` now asserts the light check runs before damage.

### Loop 22 — F8: the Tollmen arrive (same branch `f7-nights-ten-days`, PR #406)

- **PR #380 merged** (branch `feat/story-slice-5-tollmen`, head a86ae8f8; merge commit `6c901179`). Conflicts kept both sides: `index.html` (survival-phone talk card + `.late-card` rule) and `web/game.js` (imports, F6 `tollChoiceLabel` price on the Redrock prompt, `PIKE_SITE` + F7 facing/dt args in `placeEarly`). Slices 1–5 and F1–F7 still run.
- **Auto-picks killed:** all `anywhere: true` removed from `web/game.js`; `applyMidLateUse` only opens a choice card (late) or reads a text at the site (seal/mid observation); `openMidChoiceCard`/`openLateChoiceCard` run with the real site ctx; `web/mid_late_arcs.js` late guards no longer accept `ctx.anywhere` for pay-toll / run-roadblock / ally-tollmen. Smoke `late-use-no-choice` now PASSES — known-failure list emptied (`fixed_in_f8` note).
- **Pike off the hazard:** `PIKE_SITE` 2180,-2650 → 2190,-2666. Also moved off hazard radii (all sat inside a POI hazard): `TOLL_CHECKPOINT` 2276,-2690, `BOUNTY_SITE/MARKER` 2306,-2589, `LEDGER_SITE` 2362,-2532, `LEDGER_MARKER` 2361,-2531, `RELAY_SITE` 1075,-1103. `data/game/missions.json` targets updated. New smoke `f8-no-site-in-hazard`, `f8-pike-off-hazard`, `f8-no-anywhere-autopick`, `f8-late-cards-fit`.
- **L2–L6 as missions (F2 framework):** `midLateAdvance`/`midLateChoose` → `missionOnLateTransition` → `completeArcMission` (existing `missionComplete`, fail-forward ledger, L6 on `late-done`). Ledger read is a real step; tell-Nathan is a scene (Ruth reveal card, then `NATHAN · RUTH` card). `web/f8_tollmen.js`: `STORY_SITES`, `sitesInsideHazards`, `FAIL_FORWARD_CASES` (Nathan dead, council gone, no letter, no chits, Sam gone, wanted 5) → `walkLateFailForward` always reaches `late-done`.
- **Browser-found bugs fixed:** (a) resolve card `Leave the road` mapped to `leave` but the handler expected `leave-pike` — now `leave` at resolve maps to `leave-pike`, test iterates the card's own ids; (b) Ruth reveal / NATHAN · RUTH radio cards were closed in the same click by `openLateChoiceCard` — now kept up (`keepRadio` + `openLateCardAfterReveal`), dismiss or timeout opens the next card; (c) radio dismiss buttons 44 → 46 px (52 px measured).
- **Browser evidence (390×844, coarse probe, real Use + card taps only):** L1 seal card `HIGHWAY 72 · TOLL SEAL` (sealsVisible 3, roadblock true) → L2 `REDROCK TOLL CHECKPOINT` (370×396, bottom 556, no scroll, 5 buttons 50 px; no chits → `No chits. Run the checkpoint or leave.`) → L3 `VERNON PIKE · ROADSIDE STOP` (370×407, no scroll) → L4 `WATERLOO BOUNTY POSTER` → L5 `CYPRESS VAULT · TOLLMEN LEDGER` (370×269) + Ruth line + no-letter fail-forward card → L6 `THE ROAD · RESOLVE` (5 buttons 50 px) → `MAIN STORY COMPLETE · FREE ROAM`. Health at the new Pike site after 30 s: 100 → 100.
- **Resolve branches (state dumps in `docs/evidence/fun_f8/resolve_branches.json`):** `confront`, `families`, `cut` end `late-done`; `leave` fixed and shown live ending `late-done`.
- **Not seen in browser:** a 30 s sit on the old hazard spot (2180,-2650); `run`/`criminal`, Pike `play-along`/`leave`; L3–L6 mission-complete cards (state recorded only); audio. Evidence: `docs/evidence/fun_f8/playtest_f8.md`, `fix_pass_f8.md`, `playtest_state.json`, `fix_pass_f8_state.json`, `_hooks.md`, 20 shots.
- **Checks:** pytest 196 passed, 1 skipped; smoke 40 checks, 0 failed; `--selftest` OK; f7 100; f8 199; story slices 1–5 139/419/385/321/475; mid_late_arcs 183. Not touched: guns, ammo, loot table.

### Loop 23 — F9: the Sam arc (branch `f9-sam-arc` off `e63ce610`, PR #408 vs `feat/rogersville-skate-world`)

- **Sam on screen in every mid stage:** ridge (glimpse, sneak), 1205 door (hide, kinship), fence line (defend, brothers), yard (secret), barn (search hidden, mid-done — his place at 138.2, −685.2). Clip per stage in `web/story_actors.js`. Fixed anchors and one fixed fence loop: no input on Sam, no follow, no companion control.
- **Bible order + migration:** `glimpse → sneak → hide → defend → search → brothers → secret → kinship → mid-done`. Old saves: `kinship → brothers`, `brothers → secret`, `secret → kinship` (final gate); progress kept. Migration test included.
- **M2–M6:** M2 nightly probes (two probes bring the search) + yard counter (pieces that landed); M3 hide roll tied to yard pieces (needs 3), fight win keeps Sam hidden, loss = taken, hand over / send away; M4 three yard jobs; M5 brand scene with a real choice; M6 kinship tested by trust (gate 6, cap 10), the name only when earned, the coat tag closes the beat without it. Taken Sam still finishes the arc with no name.
- **Journal only:** `SAM` section — trust words, Sam's last line, the coat tag, the state of his room. No trust number or word in the HUD asks.
- **F2 framework:** M1–M6 rewritten in `data/game/missions.json` (ask, signal, steps, fail-forward, reward, next → L1), completed on the stage change.
- **Browser evidence (390×844, real Use + card taps):** `docs/evidence/fun_f9/playtest_f9.md`, `state_dump.json`, 15 shots. Hide+trust: trust 0→2→3→4→7→8→9→10, `mid-done`, name earned. Handed over: trust −4, `mid-done`, no name. Sent away: trust −1→0, `mid-done`, no name. Sam stayed on his fence loop while the player moved. Low-trust kinship card stayed open (no auto-pass). All cards fit (280–389 px, no scroll, buttons 50 px, wrapped 68 px).
- **Browser-found bugs fixed:** late arc could open before `mid-done` (now only at `mid-done`); `samNameEarned`/`searchOutcome` stuck from an earlier run (reset on each hide choice); `stageMid` probe kept the old late stage (now resets `late`/`mainDone`).
- **Not seen in browser:** mission completion cards as PNG (completion ran; journal LAST BEATS has the reward lines), sent-away end PNG (end state read), taken and dead-Sam paths, `TalkGesture`/`RepairTech` stills, audio.
- **Checks:** pytest 197 passed, 1 skipped; smoke 44 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; slices 1–5 139/419/385/328/475; mid_late_arcs 192; missions 25. Guns, ammo and loot untouched.

### Loop 24 — F10: choices, consequences and side missions (branch `f10-choices` off `b2e2f1b2`, PR vs `feat/rogersville-skate-world`)

- **Choice ledger in the save:** `profile.flags.choiceLedger` `{v:1, entries:[{id,label,day,payoff:[slotA,slotB]}]}`, six consequence slots (`checkpoint, pike-posters, council-tone, sam-line, wanted-heat, side-job`), capped at 64, same id twice updates the day. Old saves rebuild the ledger from arc fields; an existing ledger is never re-migrated. Survives reload.
- **Visible consequences (pure, `web/f10_choices.js`):** checkpoint pass (green roadblock + pass token) / watched (`run`) / locked (`criminal`, `#7a1f1a`); Pike posters exposed vs paid + Pike crew 0–3 figures + EXPOSED strip; council notice tone warm/cold/neutral (board colour + card line); Sam's last line + journal; wanted heat label; side job: `Deliver a note` (S_CHALK_3) locks after `run-roadblock`/`criminal-path`, courier run opens with `pay`/`ally`/`confront`/`tell-families`.
- **Side missions on F2 shape** (`arc:'side'`, `plate:false`, `next:null`; F2 card + reward path): Della's `On the Way Home` (3 chits), chalkboard jobs `S_CHALK_1–3` rotate by day, scrap run (6 metal + 4 cloth), courier run. Prices/rewards unchanged from F5/F6.
- **Journal:** `WHAT CAME BACK` and `SIDE JOB` sections added; no trust/heat number on the HUD.
- **All-contacts-dead walker extended:** `combinedFailureSummary` / `walkCombinedFailureAllChoices` (all contacts dead, 0 chits, no letter, no pack, Sam gone, wanted 5) cover early, mid, late, ledger and ending for all 4 resolve choices; page hooks `contactsWalker` / `contactsWalkerAll`. Real-tap browser run: 8 contacts killed, hide→turn-in, 3 yard jobs, seals, checkpoint criminal, toll signs, ledger + Ruth reveal, say nothing, confront → `MAIN STORY COMPLETE · FREE ROAM`, `late-done`, `mainDone true`.
- **Browser evidence (390×844, real taps):** `docs/evidence/fun_f10/playtest_f10.md`, `playtest_state.json`, `divergence_m1.json`, `divergence_l3.json`, `README.md`, 31 shots. M1 divergence: `hide-sam`→`talk-sam` (samLine `name`) vs `turn-in-sam` (samLine `handed-over`). L3 divergence: play-along+cut → posters `paid` crew 2, tone cold, notice `#b5502a` vs contradict+confront → posters `exposed` crew 0, exposed 2, tone warm, notice `#7a8b6b`. Both arms survive reload. Side cards: board 370×375, OWH 370×407, scrap 370×248/280, courier 370×248/306/298 — no scroll, buttons 50 px (completion cards 52 px). Chalk rotation day1/2/3 = `S_CHALK_1/2/3`.
- **Browser-found bugs fixed, re-checked live:** (a) radio cards (ending, council notice, Ruth reveal, bounty, toll seal) overflowed at 390×844 and their buttons were 46 px — portrait-phone rule caps the card at 309 px, tighter type, static action row, buttons 50 px; ending card live 306×253 at y150, `scrollHeight 249 = clientHeight 249`, `Keep riding` 50 px; council notice 370×345, `343 = 343`, buttons 50 px; (b) guide hint text drew over the radio card — `#guide-hud`/`#hint` hidden while `sh-radio-on`; (c) `stageLate` now resets `mainDone`; (d) `_hooks.md` resolve target corrected to `PIKE_SITE`. New smoke `f10-radio-cards-fit`, `f10-ledger-visible`, `f10-side-jobs-fit`, `f10-contacts-walk-ends`.
- **Not verified in browser:** `pay` pass arm, `families`/`cut`/`leave` by live tap this run, `run`/`ally` L2 arms, cold/neutral council tone strings live (cold measured by direct render), the other three resolve buttons re-tapped (same ending card), `stageLate` reset across a reload, audio.
- **Checks:** pytest 198 passed, 1 skipped; smoke 48 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; missions 25; mid_late_arcs 192; slices 1–5 139/419/385/328/475. Guns, ammo and loot untouched.

### Loop 25 — F11: endings, epilogue and after (branch `f11-endings` off `d900bbde`, PR vs `feat/rogersville-skate-world`)

- **Ending resolver** (`web/f11_endings.js`, pure): reads samPath × tollPath/checkpoint × town trust (council tone) × wanted heat × the choice ledger. Builds one ending card: id (resolve choice), title, headline, 6–7 lines, and `whatYouDid` taken only from ledger entries (catalog words; unknown ids use the entry label; empty ledger → empty list). Four endings: confront `THE HORNS COME DOWN`, families `THE FAMILIES KNOW`, cut `A CUT OF THE ROAD`, leave `THE ROAD LEFT TO PIKE`; lines vary with checkpoint, posters, council tone, Sam outcome, wanted heat.
- **Epilogue** lines for SAM, NATHAN, DELLA, PIKE, THE LOT — each varies with choices; dead / taken / turned in / gone said plainly.
- **Flow:** `late-done` → ending card → `What came next` → epilogue → `Credits` → credits card (`Return to the lot` / `New game — story only`) → free roam at 1205 with the world kept. Radio last call plays once (`lastCallPlayed` saved).
- **Post-game flag** `profile.flags.postGame {v, active, endingId, title, day, resolveChoice, lastCallPlayed, returnedToLot}` saved with the story, survives reload. **New game** resets story, arc, wanted, choice ledger, post-game flag only — not inventory, base, storage, world data or the profile file. No New Game+.
- **Failure states:** `FAILURE_STATES` no-chits, nathan-dead, council-gone, sam-gone; `endingFromFailure()` always returns a valid ending card and records `ending.failures`. Real-tap Nathan-dead arm landed on an ending card with `failures:['nathan-dead']`; walker 4 choices ok, no mismatches.
- **Evidence (390×844, real taps):** `docs/evidence/fun_f11/playtest_f11.md`, `fix_pass_f11.md`, `endings_state.json`, `playtest_state.json`, `README.md`, 23 shots. Ending cards: confront 374×567 bottom 717, `scrollHeight 395 = 395` inner body; epilogue 374×312; credits 374×293 with `Return to the lot` 66 px; `What you did` matched the ledger ids in order in all four arms (11 / 5 / 5 / 3 items). Reload after ending (confront, families): postGame kept, world state kept, card closed, no second last call. New game from credits: inventory identical, story/ledger/postGame reset, consequences back to defaults.
- **Browser-found bugs fixed, re-checked live:** (a) L6 toast drew over the ending card — `late-done` banner/toast skipped, `clearToastsForEnding()` clears toast/banner; (b) `#rsw-weapon-strip` and other bottom HUD overlapped the tall ending card — hidden while `body.ending-open`; (c) `returnToLot()` called `placePlayer(...)` with args but it takes none (Eli landed at 26,−630) — new `placePlayerAt(HOME_SITE)`; live after fix Eli at 154,−683. Live re-check: ending 374×567 bottom 717, scroll 563 = 563, strip/toast/banner `none`, `The evidence: f11_fix_ending_confront.png`, `f11_fix_after_return_confront.png`.
- **Not verified in browser:** families/cut/leave arms re-checked live after the fix (same CSS/flow; headless covers), cut/leave reload, a hand-played full run, audio (silent cloud browser; last call proven by flag + `radioVoice(8)`), heights below 844 px, the other three failure arms by real tap (in-page preview only).
- **Checks:** pytest 199 passed, 1 skipped; smoke 51 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; f11 217; mid_late_arcs 192; missions 25; slices 1–5 139/419/385/328/475. Guns, ammo and loot untouched.

### Loop 26 — F12: one tutorial, one voice (branch `f12-tutorial` off `75059b64`, PR vs `feat/rogersville-skate-world`)

- **Guide folded into the story/mission plate:** `GUIDE_STATE_VERSION` 3 → 4. While any story/mission plate is live the guide panel, marker and hint chip are off; the guide's own plate (`guide-on`) returns only in free roam after the early arc (`early-done` and `midDone || late-done`). The guide's background step walker and board prop still run while folded. Old v1–v3 saves keep their step and start with all controls marked taught.
- **Teach once:** new `web/f12_tutorial.js` — six controls (stick `#rsw-stick`, go `#rsw-go`, use `#rsw-use`/`#rsw-swing`, sneak `#rsw-crouch`, dodge `#rsw-dodge`, build `#build-btn`), `.sh-teach` amber highlight on the real button for 1.5 s (dt-driven), one at a time, flags saved in the guide state. All six were taught naturally in the fresh run; worse browser frame rate stretched the 1.5 s to ~20 s wall, so the highlight shots used the probe force hook; after reload no highlight fired again.
- **Help card:** `#f12-help-btn` (46 px `?`, right rail) and the guide `?` open the radio card `WHAT AM I MEANT TO DO?` with one line from the live mission step (306×139, no scroll, `Got it` 50 px). Seen live: L1 `Skate Highway 72 — read the toll seals`; M4 `Work the yard — three small jobs`; L2 `Read the council notice about the seals`; E2 `Ride to the wooded outskirts west of town`. Never "no goal" while a mission is open.
- **Options (Pause → Options, panel 360×403, buttons 104×50, Done 330×50):** left-handed (`opt-left`: stick 10,512 → 242,484 138×138; Go/Use/help mirrored; overlaps `[]`), stick size (`opt-stick-large`: 110 → 138 px), haptics off (`__rswHaptic()` false, no `navigator.vibrate` call), reduced motion (`opt-reduce-motion`: HUD animation `none`), text size (`opt-text-large`: `#sh-goal` 16 px, `#toast` 18 px). Saved in `rsw.options.v1`; all five kept after reload.
- **Hints never stack / never cover a card:** one `.sh-teach` at a time; help button, guide panel, highlight hidden while a card is open; `body.ending-open` / `sh-radio-on` rules hide hints.
- **§1.2 first-10-minutes marks (fresh profile, 390×844, real taps; `setPlayerPos` as a walking stand-in):** 0–1 PASS (arrival `DAY 1 · THE QUIET`, letter card, `Back to the road` in view), 1–3 PASS (First cache prompt → `Found 3 wood`, plate `Ride to the white house at 1205`), 3–6 PASS (plate E2, signal line), 6–8 **PARTIAL** — trap beat reached (clearing, `Set your trap`, hide spot) but the "second, louder cache" is not in this build's first 10 minutes (every loot place on the spawn→1205 route is risk 1; nearest LOUD place 1531 m away), 8–10 PASS (`Claim this lot`, door tier 2, E1 card). Tester parts not measurable by probe.
- **Browser-found bugs fixed, re-checked live:** (a) survival-phone CSS forced the folded guide plate on (`body.survival-mode #guide-hud{display:flex}`), giving two objective lines and its `?` taking taps — gated to `#guide-hud.guide-on`, `:not(.guide-on)` hidden, `body.guide-free-roam` stands the story plate down; live one plate in the story beat and one guide plate in free roam (`f12_fix_one_plate.png`, `f12_fix_free_roam_guide.png`); (b) build panel capped at 400 px clipped the House actions under `#bb-controls`, so a tap on Barricade hit `#bb-select-row` — portrait rule `#bb-panel{max-height:min(72vh,520px)}`, all 17 visible panel buttons hit themselves at scrollTop 0, real tap Barricade → `Front door barricaded: Makeshift (100 HP)` (`f12_fix_build_panel.png`, `f12_fix_build_panel_after_tap.png`). New smoke `f12-one-objective-line`, `f12-teach-once`, `f12-help-answers`, `f12-options-work`.
- **Evidence (390×844):** `docs/evidence/fun_f12/playtest_f12.md`, `fix_pass_f12.md`, `first10_state.json`, `playtest_state.json`, `README.md`, 52 shots.
- **Not verified:** the second louder cache (open design gap), the radio "…help…" call card, the guide `?` button (the `#f12-help-btn` path was tested), haptics vibration (no hardware — flag + source only), audio, heights other than 390×844, the §1.2 condition 2–5 shots still show the pre-fix double plate (fixed plate in `f12_fix_one_plate.png`).
- **Checks:** pytest 200 passed, 1 skipped; smoke 55 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; f11 217; f12 243; mid_late_arcs 192; missions 25; slices 1–5 139/419/385/328/475; car_parts_guide 89. Guns, ammo and loot untouched.

### Loop 27 — F13: phone UI overhaul at 390×844 (branch `f13-phone-ui` off `cc0f8317`, PR vs `feat/rogersville-skate-world`)

- **One modal rule:** `body.card-open` (set by `syncCardOpen()` each frame, same truth as F12 `f12CardOpen()`) hides the side rail (Build/Map/Kit), weapon strip, Cycle/Reload, haul pill, toasts, abandon banner, teach highlight, help button, prompt, needs, hints, minimap, touch controls, `#noir-btn`, `#gb-btn`, `#pause-btn`, clock and the guide plate (incl. free-roam `guide-on`). The card never hides itself.
- **Card layout:** `#npc-dialogue` is a flex column: title, `.dlg-body` scroll region, `.dlg-actions` pinned to the bottom; `MutationObserver` + `f13ArrangeCard` wraps every built card. Three primary actions max; 4–5 button cards (checkpoint, resolve) put the extra two in one 2-up row so every real choice stays reachable. Live at 390×844: all cards `scrollHeight == clientHeight` (arrival 366×367, letter 366×671, radio seal 306×253, bounty 306×288, Ruth reveal 306×271, ending 374×419, epilogue 374×312, credits 374×293, hunter 374×367, Nathan 374×392, council 374×562, Sam 374×399, search 374×367, checkpoint 374×382, Pike 374×441, ledger read 374×279, ledger choice 374×304, resolve 374×349, side board 374×383); buttons 50–52 px (2-up cells 58 px), credits 66 px. 360×780 spot checks all fit.
- **Type scale:** dialogue title and body 18 px, objective plate 15 px with no truncation (wraps instead; strings not shortened), guide plate 15 px, goal/raid 15 px, week/step labels 12 px.
- **Toast:** phone `#toast` and `.sh-toast` centred (`left:50%`, `translateX(-50%)`), `max-width:min(84vw,320px)`, two-line clamp, `overflow-wrap:break-word`; live 195×57 at x 98..293 (centre 195.5).
- **Top band budget:** measured at 390×844 and 360×780, with 0 and 44 px notch inset: haul 8–42, plate 50–150, week chip 154–201 (left column under the plate), goal/raid 204–242, clock 48–110 + phase 115–135, pause 7–43; no overlaps.
- **Touch HUD:** 5 visible orbs in survival (stick, Go, Use, Sneak, Dodge); Swing, Radio, Ollie, Walk hidden (Radio lives in Pause and auto-opens on a new call; Go is the one primary); Cycle and Reload on the weapon-strip row. Map sheet `rm-mapwrap` 349×240 and Kit `#fk-overlay` full screen, minimap hidden while open; both above the minimap/rail.
- **New `web/f13_phone_ui.js`** (pure layout constants + `layoutAudit`, `topBandLayout/Audit`, `controlLayout/Audit`, `cardPlan`, `phoneUiCss`, `reachableTargets`) + `f13LayerOf`/occlusion-aware `f13LayoutAuditNow` (hit-tests each centre; targets behind a higher layer are skipped as occluded; two same-layer overlapping targets still fail). Hooks `__rsw.layoutAudit()`, `__rsw.cardOpen()`. New smoke checks: `f13-modal-rule`, `f13-card-layout`, `f13-type-scale`, `f13-top-band`, `f13-orb-budget`, `f13-no-overlap` (with self-test that a synthetic 20×20 overlap fails), `f13-map-kit-screens`.
- **Browser-found bugs fixed, re-checked live:** (a) `#noir-btn`/`#gb-btn`/`#pause-btn`/clock were not hidden under cards — added to `MODAL_HIDE`; live: all `none`, audit ok; (b) free-roam guide plate stayed behind the ending card (survival `!important` rule outranked `card-open`) — higher-specificity override, guide plate `none` at 390 and 360; (c) `#bb-action` "Claim this lot" overlapped the stick — moved to the corner opposite the stick (`max-width:196px`); live: 186,518 vs stick 10,512 (390), 156,454 vs 10,448 (360), and mirrored left-handed, overlaps []; (d) audit was occlusion-blind (Pause/Options/Map/Kit returned `ok:false`) — now occlusion-aware, audit `ok:true`, `overlaps: []` in every state at both sizes.
- **Evidence:** `docs/evidence/fun_f13/playtest_f13.md`, `fix_pass_f13.md`, `layout_audit.json`, `playtest_state.json`, `README.md`, 41 shots (`f13_390_*`, `f13_360_*`, `f13_fix_*`).
- **Not verified in browser:** night-raid HUD shot (no banner in the session), 360×780 for letter/radio/NPC/Sam/search/side cards/build/map/kit (spot-checked arrival, day, checkpoint, resolve, ending, pause, options), Pause → Radio tap, Reload on the strip (no firearm drawn), Map/Kit row button heights individually, real notch insets, audio.
- **Checks:** pytest 201 passed, 1 skipped; smoke 62 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; f11 217; f12 243; f13 373; mid_late_arcs 192; missions 25; slices 1–5 139/419/385/328/475. Guns, ammo and loot untouched. Boss call noted: risk-2 cache on the spawn→1205 route goes in F15; F12 unchanged.

### Loop 28 — F14: sound that carries information (branch `f14-sound` off `c9002de9`, PR vs `feat/rogersville-skate-world`)

- **One event map** in `web/f14_sound.js` (`SOUND_EVENTS`, 13 events: mission-open, mission-done, radio-new, radio-old, help-voice, trap-spring, chase, raid-horn, breach, dawn, toll-horn, ledger-page, ending) — each with clip, bus, priority, gain dB (+ phone lift) and cooldown; each wired at its real fire site in `web/game.js` (mission id change / F2 completion card, `radioStaticBurst`, Pause→Radio, help card, `trap:triggered`, hunter raid line, `raid:warn`/`raid:start`, `raid:breached`, dawn intro, Redrock checkpoint card, ledger event, `showEndingCard`).
- **Mix (`audio-design`):** buses sfx 0, ambience −4, ui −3, voice +1, music −6 dB → compressor (−16 dB, 6:1) → limiter (−3 dB, 20:1), master headroom 0.82 (−1.72 dB). Card open: ambience −4 → −22 dB, music −6 → −18 dB (0.18 s ramp); priority cue ≥ 4 pulls ambience a further −6 dB (−28 dB) for 0.9 s. Worst-case cue + bed through master −3.3 dBFS. Numbers computed offline from the gain model, not from a render.
- **New sounds: none.** All 13 cues reuse 9 recorded clips already in `web/audio/` (Mixkit Free License / Freesound CC0 / in-repo generated wind; CREDITS files). 0 bytes added to the download.
- **Haptics:** `hit` `[12]` ms at hit taken and melee land; `breach` `[30,40,30]` ms at `raid:breached`; gated by the F12 Options haptics switch. Live (vibrate stubbed to a counter): ON → 2 calls, OFF → 0 calls.
- **Dedupe + pre-unlock:** `createEventGate` drops a second request inside cooldown (`cooldown`) or in flight (`inflight`), queues up to 3 one-per-event requests for 2.5 s while locked, drops the rest, flushes once on unlock. Live: locked fires → `locked-queued` ×3, `ending` → `locked-dropped`, nothing playing; real tap → `locked:false, queued:0, playing:true`, three `flushed-after-unlock` rows with `played:true`; `radio-new` right after → `inflight`, after cooldown → `ok`.
- **Browser-found bug fixed, re-checked live:** queued events never flushed in the page — `f14SyncUnlock` only ran from the play loop and `f14Fire`, which do not run on the title screen, and after the tap the foley pack was still decoding. `gameAudio.onUnlock()` listener now calls `f14SyncUnlock()`; flushed cues wait for `foley().ready` (bounded 24 × 125 ms) and dropped ones are logged. Shot `f14_fix_unlock_flush.png`.
- **Evidence (390×844, fresh profile):** `docs/evidence/fun_f14/playtest_f14.md`, `fix_pass_f14.md`, `sound_log.json` (21 rows + fix pass), `playtest_state.json`, `README.md`. Sound log covers all 13 events; `help-voice` was real-fired via `#f12-help-btn`, the other 12 were probe-forced through `__rsw.f14Fire(key)` and marked so. Duck: closed −4/−6 → card open −22/−18 (`cardOpen:true`) → important cue `cueDuck:true` → closed −4/−6. Shots `f14_duck_card_open.png`, `f14_haptics_off.png`.
- **Not verified:** nothing was heard — the cloud browser is silent and no phone speaker was available; the sound log, `audioState()` numbers and the offline gain math stand in. Real routes for `raid-horn`/`breach`/`dawn` not exercised live (`raidEvent('shelter',1)` did not start a raid); only 390×844 tested; screenshots cropped from a full-page capture.
- **Checks:** pytest 202 passed, 1 skipped; smoke 65 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; f11 217; f12 243; f13 373; f14 329; game_audio 258; mid_late_arcs 192; missions 25; slices 1–5 139/419/385/328/475. Guns, ammo and loot untouched.

### Loop 29 — F15: progression, pacing and content fill (branch `f15-pacing` off `9fcfd5ef`, PR vs `feat/rogersville-skate-world`)

- **Unlock table by day** — one source `web/f15_pacing.js` (`UNLOCK_TABLE`, 10 rows), published in `docs/design/F15_UNLOCK_TABLE.md`, read by the journal `TEN DAYS — ONE NEW THING A DAY` section and the gate `isUnlocked(kind, id, day)` (opens at the dawn of its day). Every key checked against source data: piece/recipe (`base_pieces.json`, `recipes.json`), weapon spawns (`WEAPON_DEFS`, melee/tools only), side jobs (`missions.json`), night events (`NIGHT_KINDS`/`NIGHT_RAMP`).
- **Waking summary, three lines** on the dawn card: `Last night: …` / `Today: …` (from the live mission ask) / `Dark in N min.` — sits with the mission plate, does not replace it. Seen live: `Last night: the raiders left at dawn.` / `Today: Raiders are leaving.` / `Dark in 11 min.`
- **Discoveries (4):** `note` The Folded Note (56,-653) +1 chit; `cache` The Turnaround Cache (108,-672) +2 wood +1 cloth; `yard` The Quiet Yard (196,-660) +1 food +1 water; `view` The Strip Overlook (2150,-2640) +2 chits. All outside hazards and footprints, Use at site → card → reward once → journal `FOUND ALONG THE WAY`. Live: rewards matched, second Use gives nothing, cards 374 wide no scroll, buttons 50 px.
- **Boss's call from F12:** risk-2 cache `f15-route-cache` **Leaning Oak cache** (88,-657), ground, risk 2, noise radius 15, 5.9 m off Turner Lindsey Rd; landmark **The Leaning Oak** at (84,-661) (real prop in `web/landmarks.js`, named in the guide home hint and journal).
- **Difficulty by sim** (`web/f15_sim.js`, real raid rules; ammo spent 0 all nights, survived all 10): nights 1–3 fresh + barricade + skateboard/crowbar → HP lost 0/0/0; nights 4–5 fence ring + crowbar/hatchet → 0/0; nights 6–7 fence ring + hatchet → 9/9; nights 8–9 prepared yard + hatchet → 45/45; night 10 → 90 (10 HP left). Baselines: fresh yard breaks 4–10; fence ring with no plan breaks 4–7; T1 ring breaks night 10. Tuning the sim asked for (only `web/f7_nights.js`): raiders hit barriers for 12 from night 4 and 24 on the finale (was 3–5 / 12), interval 2.5 s, `WAKE_WINDOW_S = 8`. No prices, rewards or loot table touched. Numbers in `docs/design/F15_PACING_RESULTS.md`.
- **Browser-found bug fixed, re-checked live:** the boss's risk-2 cache was not on the road — `kind:'house'` sent it through `relocateLootIndoors` into building 370 as a cupboard at (110.33, −675.48). Fix: `relocateLootIndoors` skips `fixed: true` places; route cache kind `container` (duffel), label `Leaning Oak cache` (no double "the"). Live: `listPlaces()` row `{x:88, y:-657, access:'ground', risk:2, noiseRadius:15, fixed:true}`, prompt `Search the Leaning Oak cache · LOUD 15 m · find metal, wood, cloth`, taken → `Found 1 parts, 2 fuel · Rare`. Shots `f15_fix_route_cache_prompt.png`, `f15_fix_route_cache_taken.png`. New smoke `f15-unlock-keys`, `f15-waking-summary`, `f15-discoveries-safe`, `f15-route-cache-landmark`, `f15-difficulty-tiers`.
- **Evidence (390×844, fresh profile, real taps):** `docs/evidence/fun_f15/playtest_f15.md`, `fix_pass_f15.md`, `ten_day_run.json` (all 10 rows match the table, `mismatches: []`), `difficulty.json`, `playtest_state.json`, `README.md`, 30 shots (journal per day, ten-days sheet, four discovery cards, weapon take, waking day 6, landmark, route cache).
- **Not verified:** browser night-raid play for difficulty (sim numbers only); a second waking-card PNG (day 7/8 lines read via hook); 360×780; the framing of `f15_fix_leaning_oak.png` was not viewed (the verified prop shot is `f15_landmark_leaning_oak.png`); the cloud rig misses a raw mouse click on the Use orb, so the cache take used `pressUse()` (the handler behind the orb).
- **Checks:** pytest 203 passed, 1 skipped; smoke 70 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; f11 217; f12 243; f13 373; f14 329; f15 615; mid_late_arcs 192; missions 25; slices 1–5 139/419/385/328/475; landmarks 83. Guns, ammo and loot table untouched (only the one ordered route cache added).

### Loop 30 — F16: real-device, performance and release polish (branch `f16-polish` off `9e8be80c`, PR vs `feat/rogersville-skate-world`)

- **Save migration audit:** `web/f16_polish.js` `MIGRATION_ROWS` (93 rows: flag | slot | appeared in | old-save default | test) published in `docs/design/F16_SAVE_MIGRATIONS.md`; each row tested by building an old save without the flag and running the real load/normalize path. No flag dropped silently. One gap fixed: `newGameStory()` did not reset F15 `found`/`weapons`, so story-only reset left old discoveries set — now resets F15 state with story.
- **Corrupt save recovery + reset (`web/survival_save.js`, `web/ids.js`):** garbage or half-written save → copy kept at `rsw.survival.v2.broken`, message `Save could not be read — a copy was kept and a fresh run started.`; future version → copy kept at `rsw.survival.v2.newer`, `Save is from a newer version — a copy was kept and a fresh run started.`; damaged main with a good backup → `Main save was damaged; restored the last good backup.`; old-shaped save loads with no message and keeps progress (day 3, mid `kinship` → `brothers`). Two options rows in Options (two-step `Tap again`, 104×50 px): `#f16-reset-story` (story, arc, ledger, post-game, F15 found — keeps base, inventory, options) and `#f16-reset-all` (full reset, page back to title, options defaults, town/world data untouched).
- **Browser-found bug fixed, re-checked live:** save-recovery messages were hidden under the arrival card, their timer ran out while hidden, and the 2-line toast clamp cut the sentence. Now notices queue (`f16QueueNotice`/`f16TickNotices`) until no card is open and show in a 320 px notice toast (`.sh-toast-notice`, no clamp) for 5–7 s; the onboarding toast queues behind. Live: garbage → full sentence, x 35 y 292 320×57, 5289 ms left; future → full sentence, 5962 ms left; `.newer` holds the blob. Shots `f16_fix_corrupt_garbage.png`, `f16_fix_corrupt_future.png`.
- **Accessibility (`docs/design/F16_ACCESSIBILITY.md`):** 25 contrast pairs, all ≥ AA (lowest 4.64:1 `journal-empty`; dialogue card 14.41, paper ink 10.76, radio body 11.16, HUD goal 8.29). Three fixes: journal kicker `#B35C3E` → `#8C4630` (3.20 → 4.77), journal close background (4.37 → 5.73), HUD objective plate alpha .58 → .76 (4.29 → 8.29). Live pixel reads: HUD haul 11.48, clock 15.97, radio 16.91. Text size Large reaches 20 selectors plus survival overrides (live: plate 15 → 17 px, toast 18, journal beat 18, options label 19; card 360×517, 8 buttons 50 px, fits). Reduced motion stops shake (`setReducedMotion`) and flashes (`actionFlash` early return, `hitEdgeFlash` guarded, CSS `none`), live transition 0.18 s → 0 s. Haptics off → 0 vibrate calls (on = 2). Left-hand + large stick: stick 242,484 138×138, Go 10,770, Use 14,658, audit `{ok:true, overlaps:[]}`.
- **Performance (cloud software renderer, 390×844 — relative only):** load 1412 / 4802 / 4805 ms (response/DCL/load); FID 321 ms (real tap); heap 775.7 → 883.42 MB; town 26 frames avg 312.6 ms (3.2 fps) p95 343.2 max 1201.5; night raid (1 raider) 18 frames avg 456.2 ms (2.2 fps) p95 605.2 — about 1.46× the town frame cost. Real fps, thermal, battery and FID on a phone are owed to the device sheet.
- **Sheets for jesce:** `docs/design/F16_DEVICE_TEST_SHEET.md` (one page, 14 numbered iPhone Safari steps with what good looks like + what to write down: frame rate, speaker sound, notch, haptics, backgrounding, text size, reduced motion, left-hand, save reload, rotate) and `docs/design/F16_FUN_GATE.md` (the five §1.1–§1.4 questions + five blank tester rows).
- **Evidence:** `docs/evidence/fun_f16/playtest_f16.md`, `fix_pass_f16.md`, `perf.json`, `playtest_state.json`, `README.md`, 14 shots. New smoke: `f16-save-migrations`, `f16-corrupt-save`, `f16-contrast`, `f16-reduce-motion`.
- **Not verified in browser:** live hit-flash frame under reduced motion (headless guards only), pixel contrast for journal/options/dialogue cards (design table + headless test only), 360×780; audio, vibration hardware, notch, backgrounding and real frame rate need a real phone.
- **Checks:** pytest 204 passed, 1 skipped; smoke 74 checks, 0 failed; `--selftest` OK; known-failure list empty; f7 100; f8 199; f9 697; f10 543; f11 217; f12 243; f13 373; f14 329; f15 615; f16 642; mid_late_arcs 192; missions 25; slices 1–5 139/419/385/328/475. Guns, ammo and loot table untouched.
