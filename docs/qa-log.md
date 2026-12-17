# QA log — third agent (QA + docs lane)

No game code, models, assets, or shared files are edited here. Each loop: pull base, review open PRs, run existing tests, check the guided route, log findings.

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
## Verifier - 2026-12-17 - prop-tarped-crate rebuild (PR #103, `model/prop-tarped-crate`)

Branch: `verify/prop-tarped-crate` = base `a3e458b` (PR #103 base is `0ffae38`, 6 commits behind; branch `model/prop-tarped-crate` confirmed in the PR) + PR #103 head `4f4e737ac4c7499abf1980e744c9bb53dcf70d32` merged `--no-ff` (merge `c0ffc39`); only conflict `COORDINATION.md` (kept base 297 lines + PR line). Adds this report, one `COORDINATION.md` line, 24 screenshots and `web/props_verify_test.html` (verify-branch-only prop-list page, `prop-tarped-crate` entry added; no base game code touched). PR #103 open, not merged.

Status: **ISSUES**. The file contract passes: 10 PR files, GLB 199,940 B / SHA-256 `9ccb0b6fcec00e0d424b93286fbac21054c488df5881d0d783177e55007e82e0`, manifest 74 -> 75 with entry `prop-tarped-crate` bytes 199,940, spec check PASS 1/1, node tests 8/8 files 30 PASS 0 FAIL, 3 nodes with the exact names, 2 draws, 2 materials, 988 paint + 988 ink = 1,976 tris, 15 parts / 15 hull / 0 detail, 15/15 AABBs match the spec (<= 2.86e-8 m), one 1024 atlas embedded = PR PNG byte-identical, 0 near-black atlas px (min luma 31.42), ink 0.008 m in 15 closed inward shells, 0 zero-area / 0 out-of-tile UV tris, prop id already wired (`web/model_pack.js:107` `nightProps.tarped_crate`, preloaded `web/game.js:425`, asserted `tests/js/model_slots_test.mjs:34`). All critic P1s are confirmed in the file and visible in the real game at 390x844, plus both sides and the back are near-black in noon daylight and the prop is fully black at night.

### Critic findings - confirm / refute in the file and the real render

- **P1-1 UV mapping - CONFIRMED (render + file).** All 15 parts use box UV (`style="box"` x15 in `layout.py`; the `cyl` branch at `build_prop_tarped_crate.py:316` is unused). **Ridge sides:** 24 side tris of `Tarp_Ridge` map u=(z-zmin)/(zmax-zmin) and v=(ymax-y)/(ymax-ymin) exactly (max err 2.4e-5 px): the tile's u axis (lateral shading: tile column mean luma 122.9-132.7 in columns 0-64 vs 59.7-107.6 in columns 80-191) runs along the 0.80 m length (240 px/m), and the tile's v axis (length, cross creases) runs across the 0.10 m height (1,920 px/m = 8.0x the ridge top face's v density 240 px/m) - the top-view tile is rotated 90 deg against the correctly mapped top face (u=x 800 px/m, v=z 240 px/m). **Tarp_Top edges:** top face u=x 256 px/m, v=z 320 px/m; z-edge faces (36 tris, y 0.688..0.772) map u=x 256 px/m, v=y full tile / 0.10 m = 2,560 px/m (8.0x the top face v density, 10.0x its u density); x-end caps (16 tris, y 0.695..0.765, 0.06 m taper) map v=y 2,560 px/m (8.0x / 10x). Critic's "8-13x" measured here as **8.0x (vs top v) to 10.0x (vs top u)**; 13x not reproduced. **Crate_Body:** each of the 4 vertical sides maps the full 256 px tile once (±x sides u=z over 0.72 m, ±z sides u=x over 0.92 m, v=y over 0.64 m; rule err <= 1e-5 px) = identical planks/nails on all 4 sides (4x around), only the bottom 43.75% of the tile (y 0..0.28) shows below the tarp. **Battens:** each 70 mm batten has 8 side facets mapping u-spans 0.32-0.66 tile per facet with v full tile per 0.32 m segment; UV area 345.2% of the tile = **tile repeated 3.45x** over the batten (u 1,371 px/m vs v 150 px/m = 9.1x anisotropy). **Ropes:** 8 length facets alternate u=length 0.8 m (160 px/m)/v=36 mm (3,556 px/m) and the 90-deg-swapped mapping on neighbouring facets; caps map the full 128 px tile on 36 mm; UV area 388.4% = **tile 3.88x** per rope (critic's 2.6-4x range confirmed; measured rope value 3.88x, not 2.8x). **Thin drape/flap/hem edges:** 36 mm caps map the full 256 px tile on 0.036 m (7,111 px/m vs 256 px/m in u = 27.8x on top edge faces, 12.2x on 0.036x0.44 side caps). **In the render:** the ridge ends/front show concentric curved "loaf" bands (top-tile crease lines on the tapered ends) and alternate lit/dark flanks along the ridge sides (`day-ridge`, `day-top-closeup`, `day-top-ends`); the `Tarp_Top` front edge is a smeared golden band with stretched stripes and blocky magnified hatch/stitch patches above the front drape (`day-ridge`, `day-top-ends`, `day-full`, `day-34`); drape/flap/hem side caps show dense vertical striping (full tile squeezed into 36 mm: `day-hem`, `day-corner`).
- **P1-2 same-facing coplanar - CONFIRMED in file; NOT refuted by render (not clearly visible).** Re-measured: **7,965.1 mm2 same-facing in 14 tri pairs (8 part pairs), 0.0 mm2 opposite-facing**; exposed **2,121.6 mm2**: `Tarp_Top`/`Tarp_Side_L` 1,000.0 at x=-0.50 and `Tarp_Top`/`Tarp_Side_R` 1,000.0 at x=+0.50 (20 mm x 100 mm strip, y 0.70..0.72, z +-0.05), `Tarp_Top`/`Rope_Cross_A` 60.8 and `/Rope_Cross_B` 60.8 at z=+-0.40 (30.4 each end cap) = 121.6; hidden/ground: `Crate_Body`/each batten 1,460.9 (730.4 at y=0.64 under the tarp + 730.4 at y=0 on the ground) = 5,843.2. Matches the critic to 0.1 mm2. In the real render the top/side strips sit on the shadowed sides (both sides 90.8-92.6% under luma 30 at noon; the dedicated side closeups `zfight-side` / `zfight-sideL` are nearly black), so z-fighting flicker is not seen in the day stills; the top/side rim reads as a thin bright seam (`day-top-ends`, `ridge-side2`). Defect stays open from the file.
- **P1-3 shape honesty - CONFIRMED (file + render).** `Tarp_Front`/`Back`/`Side_L`/`Side_R` inner faces are **4.00 mm** clear of `Crate_Body` at the thick rings (10.0 mm at thin fold rings: inner face ranges -0.3701..-0.3640 etc.); `Tarp_Top` underside y 0.680 vs crate top y 0.640 = **40.0 mm** (enclosed by the drapes); battens vs tarp gap 4.0 mm (front/side) and 40.0 mm (top); batten bounds equal the crate outline (FL x -0.46..-0.39, z -0.36..-0.29) and the batten is proud of the crate only at the base: **18.0 mm at y=0, 11.2 at 0.01, 4.3 at 0.02, 0.9 at 0.025, -1.3 at 0.03, -10.1 at 0.05** -> only the bottom ~25 mm shows. Hem x +-0.40 vs front drape +-0.50 = **0.10 m short each side**, y 0.27..0.33, sharing the z plane -0.400..-0.364 with the front drape and flap; flap x -0.05..0.45 (**centre +0.20, asymmetric**), y 0.15..0.35; ropes x +-0.18 (outside the ridge +-0.12), y 0.772..0.808 (8 mm into the tarp top, whose top face is y 0.78), **z +-0.40 flush with the top panel front/back faces**. Critic hidden 383/988 = 38.8% (battens 35/48 = 72.9%, hem 36/56 = 64.3%, front 42/80, flap 22/56, back 30/80, sides 29/80 and 27/80, ropes 17/60, ridge 14/72, top 9/96); own ray sample 536/988 = 54.3% (also counts inner faces against the crate and faces under the tarp). **In the render:** `day-batten-foot`, `day-corner`, `day-34`, `day-full` show only tiny dark ~25 mm corner feet at the bottom corners - no corner battens along the height; `day-hem`, `day-corner`, `day-flap`, `day-34` show the hem as a smeared/blocky horizontal strip that stops short of the side edges; the flap hangs on the right of the front (local +x) from y 0.35 to 0.15 with an ink bottom/side outline (asymmetric, readable as a hanging flap); `day-top-closeup`, `day-ridge`, `day-full`, `day-34` show the ropes as two **straight octagonal bars with blunt chamfered ends cut flush at the tarp front/back edge**, lying on top with no wrap or tie-down (from the front they read as two beige tabs at the top front edge; facet strand patterns jump at facet seams); the tarp reads as a rigid straight-edged box shell with a 40 mm overhanging lip and a dark ink seam under the lip (`day-contact`, `day-hem`, `day-batten-foot`) - the 4 mm / 40 mm air gaps are not readable as open gaps in the render.

### Other measured findings

- **Daylight shading (new, not in critic):** noon gameplay prop median 64.5, p10 4.5, p90 103.9, 26.9% < 30, 7.7% > 110 (ring background median 81.3, 10.0% < 30). Review full views: front med 72.1 (13.6% < 30, 14.6% > 110), 3/4 med 64.5 (27.4% < 30), top med 65.4 (25.7% < 30); **back med 0.0, mean 4.6, 95.7% < 30**; **+x side med 4.7, mean 9.9, 92.6% < 30**; **-x side med 4.8, mean 12.1, 90.8% < 30**. Both side faces and the back are near-black in noon daylight; only the front and top read (closeups: `day-34` med 64.5 / 30.5% < 30, `day-closeup` med 80.7 / 19.6% < 30, `day-top-closeup` med 82.7 / 22.8% < 30, `day-ridge` med 89.6 / 20.6% < 30 / 28.9% > 110, `day-contact` med 64.5 / 16.3% < 30, `ridge-side` med 10.4 / 71.0% < 30); ink outline 83.7-98.7% < 30 in closeups.
- **Night (cycle 103.2, night progress 0.860, HUD "22:19"):** gameplay prop 5,016 px median 0.0, mean 1.1, p90 3.4, **max 25.2, 100% < 30** (ring background median 10.7, p90 35.0, 81.6% < 30 - the prop is black even against the night ground); review night-front mean 1.1 / 99.6% < 30, night-closeup mean 0.9 / 99.5% < 30, night-top mean 3.6 / 99.7% < 30, night-back mean 2.9 / 99.8% < 30. No night lighting/emissive; silhouette only.
- **Gameplay scale and cost (390x844, noon `12:07`):** player map (1109.9, -899.2) ground 1.4676, world height 1.86 m; prop placed at runtime (no base placement code) map (1111.127, -900.507), world y 1.4808, 1.55 m ahead + 0.90 m right of the player, rotY 1.630; camera (1103.003, 3.412, 897.136) fov 70. Prop mask **5,016 px** (paint 4,736 = 94.4%, ink 280 = 5.6%) bbox (214,398)-(300,465) = **87 x 68 px**; player mask 4,694 px bbox (169,341)-(217,486) = 49 x 146 px; prop height 68 px = 46.6% of the player (world 0.86/1.86 = 46.2%). Live cost **+2 calls / +1,976 tris** (119 vs 117 calls; 1,336,225 vs 1,334,249 tris). At gameplay size it reads as a small olive tarp-covered box with a brown wooden base.
- **Atlas (passes):** 1024x1024 RGB, 48,833 B, embedded PNG = PR PNG byte-identical; 15 tiles (Crate_Body/Tarp_Top/Tarp_Front 256, sides 224, Back/Ridge 192, Flap/Hem 160, ropes 128 x2, battens 96 x4), tile area 46.9%, min gutter 4 px, spill 4,375 px (4,344 at 1 px, 31 at 2 px; none touches a tile); background (110,112,72) = tarp #6E7048; 124 colours, luma 31.42..211.02 mean 104.12; **0 px < 20, 0 < 24, 0 < 30, 569 < 36**; tiles 8-21 colours (min luma: Tarp_Ridge 31.42, Hem 34.35, battens 36.03, ropes 79.53); `paint_atlas.py` re-run in /tmp: 50,994 B, **0 differing px** of 1,048,576. The atlas itself is good hand-painted work; the failures are UV mapping and shape.
- **Docs/scripts P2s (confirmed):** README line 233 "not in `web/model_pack.js` yet" stale; README line 247 "one merged shell over the 15 hull parts" = one ink mesh with 15 closed shells; no blank line before "## Buildings" (line 260); spec line 3 stale; spec "Sheet traps" repeats the rope/batten line 6x (lines 61-66); 4 Done-when boxes unchecked; spec line 46 ink 0.95 / 0.10 / `Col` vs built ink 1.0 / 0 / no `COLOR_0` (accepted style deviation, README documents); `build_prop_tarped_crate.py:611` loads `strip_glb_extras.py` (not in repo); `build_prop_tarped_crate.py:25` and `apply_docs.py:6` set `REPO = HERE/../../skate-refs`; header line 19 workspace path; `docs/MODEL_STATUS.md` lines 3, 7 still 58 active / 23 reserved, no tarped row; spec tri table Crate_Body 84 and ropes 56 stale vs built 76 / 60.

### Files, PR head, checks

| Item | PR | PR head | GLB bytes | Tris (paint + ink) | SHA-256 |
|---|---|---|---|---|---|
| prop-tarped-crate | #103 | `4f4e737` | 199,940 | 988 + 988 = 1,976 | `9ccb0b6fcec00e0d424b93286fbac21054c488df5881d0d783177e55007e82e0` |

- PR #103 = 10 files, +1,339 -0, 1 commit: `COORDINATION.md` (+1), `models/README.md` (+32), `models/manifest.json` (+5), `models/prop-tarped-crate/prop-tarped-crate.glb` 199,940 B, `prop-tarped-crate.blend` 180,384 B, `prop-tarped-crate-paint.png` 48,833 B, `build/{apply_docs.py 117, build_prop_tarped_crate.py 620, layout.py 149, paint_atlas.py 415}`.
- GLB 199,940 bytes at the stated SHA; JSON chunk 4,116 B, BIN 195,796 B; generator `Khronos glTF Blender I/O v5.2.40`; `extensionsUsed` = `KHR_materials_specular` only (no Draco/meshopt); 1 scene, 2 meshes / 2 primitives = **2 draws**, 3 nodes (`PropTarpedCrate_Root` children `[PropTarpedCrate_ink, PropTarpedCrate_Paint]`), 9 accessors, 10 bufferViews, 1 image, 1 texture, 0 skins / 0 animations / 0 cameras / 0 lights.
- `models/manifest.json` parses; entry `prop-tarped-crate` file `prop-tarped-crate/prop-tarped-crate.glb`, bytes 199,940 (models 74 -> 75). `python3 tools/check_model_spec.py models/specs/prop-tarped-crate.md`: `PASS prop-tarped-crate`, `1/1 specs pass`, exit 0. `node tests/js/*.mjs`: 8/8 files exit 0 (30 PASS, 0 FAIL: base_house_barricade 4, base_house_glb_swap 1, base_house_raid 4, base_piece_dropin 7, blueprint_pickups 1, model_slots 6, start_route 1, weapons 6).
- Materials: `mat_prop-tarped-crate` (baseColorTexture 0, roughness 0.95, metallic 0, specularFactor 0.2, doubleSided true, no emissive); `ink` (#2A1C14 linear, metallic 0, roughness default 1.0, specularFactor 0, single-sided, no `COLOR_0`) - same accepted style deviation as earlier props.
- Paint mesh: 1,768 raw verts / 524 welded, 988 tris, 15 components, 1,482 edges 0 bad, attributes POSITION + NORMAL + TEXCOORD_0 + COLOR_0 (3 values, counts 796 / 172 / 800 = 1,768). Ink mesh: 2,012 raw / 524 welded, 988 tris, 1,482 edges 0 bad, **15 closed shells** (tris / welded verts: 96/50, 80/42 x4, 76/40, 72/38, 60/32 x2, 56/30 x2, 48/26 x4), all inward (volumes -0.441581..-0.001903 m3), HullPart u 15 unique values k/255, v = 1.0.
- Ink growth (nearest paint surface): min 0.00, p10 1.91, median 8.67, p90 11.32, p99 11.82, **max 11.87 mm**; bins <0.01: 16, 0-6: 129, 6-10: 197, 10-14: 182, >14: 0; 40 welded ink verts grounded at y=0, none below; ink bounds x +-0.5082 (+8.2 mm), y 0..0.868 (+8.0 mm), z +-0.4081 (+8.1 mm) vs paint bounds +-0.50 / 0..0.86 / +-0.40.
- Parts: 15/15 components match the spec table size + centre (max dev 2.86e-8 m); tri rows spec -> built: `Crate_Body` 84 -> 76, `Rope_Cross_A`/`B` 56 -> 60 each; the other 12 rows exact, total 988 kept; all 15 hull (min dim 0.036 m drapes/flap/hem/ropes, 0.07 battens, 0.10 top/ridge).
- Nodes/extras: scene `audit_class=prop`, `audit_size_m=1.00,0.80,0.86`, `audit_expected_parts` 15; root `style=painted-ink-v1`, `prop_tarped_crate_slug=prop-tarped-crate`, `source_mesh_count=15`, `source_tris=988`, `source_bounds=[-0.5,0.0,-0.4,0.5,0.86,0.4]`, `hull_skips=[]`, `dropped_parts=[]`, `ink_thickness=0.008`, `paint_parts` 15 rows sum 988; ink node `hull_parts` 15 rows sum 988, `audit_role=ink`, `ink_thickness=0.008`.

### Verdict

**ISSUES**. The file contract passes (199,940 B / SHA, 10 PR files, 3 nodes, 2 draws / 2 materials / 1,976 tris, 15 parts / 15 hull / 0 detail with 15/15 AABBs matching, one 1024 atlas with 0 near-black px embedded = PR PNG, 0 zero-area / 0 out-of-tile UV tris, 0.008 m ink in 15 closed inward shells, grounded exact bounds, prop id already wired in `web/model_pack.js:107`, spec checker PASS 1/1, node tests 8/8 files 30 PASS 0 FAIL, live +2 calls / +1,976 tris, test page 14/14 PASS + 4 skipped). The atlas is good hand-painted work, but the UVs break the most visible faces: the ridge side faces show the top-view tile rotated 90 deg, the `Tarp_Top` front/back edges and ends squeeze the top tile 8.0-10.0x, batten and rope tiles repeat 3.45x / 3.88x, and every thin edge cap smears the full tile. 7,965.1 mm2 of same-facing coplanar faces sit in 14 tri pairs, 2,121.6 mm2 exposed (top/side rim 2,000.0 at x=+-0.50, rope end caps 121.6 at z=+-0.40; the other 5,843.2 hidden or on the ground). The shape does not hold up close: the tarp is a rigid box shell floating 4 mm off the crate sides and 40 mm above the crate top, the battens are 72.9% buried (only ~25 mm feet show at the bottom corners), the hem band stops 0.10 m short of each side and is 64.3% hidden (it pokes through the drape as a smeared/blocky strip), the flap is asymmetric (+0.20 m) and 39.3% hidden, and the ropes are straight octagonal bars cut flush at the tarp front/back faces with no wrap or tie-down. In the real 390x844 render all of these are visible, and readability fails in day and night: both side faces and the back are 90.8-95.7% under luma 30 at noon (back median 0.0), and at night the prop is 100% < 30 (max 25.2, median 0.0) against a night background median of 10.7.

Shots (`models/screenshots/`, 24): `tarped-crate-verify-day.png` (noon, gameplay camera, prop beside player at 390x844), `tarped-crate-verify-day-page.png` (browser page with HUD, 390x844, player + prop for scale), `tarped-crate-verify-day-full.png` (full front), `tarped-crate-verify-day-34.png` (lit 3/4 closeup: ridge, rope bars, smeared top edge, hem/flap, crate + tiny foot), `tarped-crate-verify-day-closeup.png` (cropped closeup), `tarped-crate-verify-day-back.png` (back, near black), `tarped-crate-verify-day-side.png` (+x side, near black), `tarped-crate-verify-day-side-lit.png` (-x side, near black), `tarped-crate-verify-day-top.png` (3/4 high view), `tarped-crate-verify-day-top-closeup.png` (ridge + rope bars cut flush), `tarped-crate-verify-day-ridge.png` (top front edge squeezed strip + ridge ends), `tarped-crate-verify-day-top-ends.png` (squeezed top end / blocky tiles), `tarped-crate-verify-day-hem.png` (hem stops short, thin cap striped), `tarped-crate-verify-day-flap.png` (flap + smeared hem), `tarped-crate-verify-day-corner.png` (corner, hem end, foot), `tarped-crate-verify-day-batten-foot.png` (low closeup: ~25 mm batten foot + tarp lip), `tarped-crate-verify-day-contact.png` (low contact view), `tarped-crate-verify-night.png` (night 0.860, gameplay camera, prop black), `tarped-crate-verify-night-front.png`, `tarped-crate-verify-night-closeup.png`, `tarped-crate-verify-night-top.png`, `tarped-crate-verify-night-back.png`, `tarped-crate-verify-test-render.png` (test page 360x480 render), `tarped-crate-verify-test-page.png` (test page 14/14 PASS + 4 skipped).

Test page (`web/props_verify_test.html`, verify-branch only, 5 entries): `prop-tarped-crate` PASS 14/14 (MODEL_IDS.nightProps.tarped_crate, manifest load, 2 draw meshes, mesh names Paint + ink, 1,976 tris, materials, static prop, paint bounds, ink shell 0.0080 m, root extras), 4 skipped (floodlight, sandbag-stack, wood-crate, steel-drum not in this branch's manifest), 0 failed.

### NOT VERIFIED

- `.blend` not opened; build scripts not run (`strip_glb_extras.py` is not in the repo; needs Blender 5.2); `audit_model.py` not run; `night_raid_sheet.webp` reference sheet absent (sheet match not checked).
- Critic figures quoted, not re-measured: hidden-tris per-part breakdown (38.8% total; own ray sample 54.3%), sheet traps content. Re-measured directly: bytes/SHA, nodes, extras, tris, bounds, part AABBs, UV zero-area/in-tile/mapping rules, per-part UV area, coplanar pairs (to 0.1 mm2), gaps, batten proud profile, ink shells/growth, atlas pixels/tiles/spill/luma, hidden-tris own sample, paint_atlas.py re-run pixel diff, test page checks, node tests, spec checker.
- Z-fighting with the ink hidden or in another renderer: not rendered. The exposed coplanar strips are on the shadowed side faces (90.8-92.6% < 30) and z-fighting flicker was not observed in the day stills; the defect is confirmed from the file only.
- A fix pass on PR #103 (none exists at review) and the PR after a rebase: verified merged onto base `a3e458b` (PR #103 base is `0ffae38`, 6 commits behind); PR #103 open, not merged.
- Game placement by game code: no base code places night props yet; the prop was inserted at runtime via `modelPack.load`/`peek` clone at one street-corner spot (map 1111.127, -900.507, rot 1.630 rad), grounded on `groundAt` only; no collision, no night light/pool, no save/load.
- Review-camera closeups (`day-full`, `day-34`, `day-closeup`, `day-back`, `day-side`, `day-side-lit`, `day-top`, `day-top-closeup`, `day-ridge`, `day-top-ends`, `day-hem`, `day-flap`, `day-corner`, `day-batten-foot`, `day-contact`, `night-front`, `night-closeup`, `night-top`, `night-back` and the two zfight shots) use a custom camera in the live game scene, not the gameplay camera or HUD; canvas day/night/mask shots use the game camera without HUD; `day-page` and `test-page` are browser screenshots.
- Real phone, other viewports, touch inputs, frame rate; live raid/night gameplay with the prop (no placement path); other times of day beyond noon 30.55 and night 103.2.
- The test page on base: `web/props_verify_test.html` exists only on the verify branch; on this branch the floodlight, sandbag-stack, wood-crate and steel-drum entries are skipped because those props are not in this branch's manifest (PR #97, #98, #99, #101 not merged).
- The next props in the queue (board-stack #105, planter-box #107, garden-plot #109, workbench-crafting #111) and the buildings after them: not started.
