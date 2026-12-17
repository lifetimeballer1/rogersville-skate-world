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
## Verifier - 2026-12-17 - prop-steel-drum rebuild (PR #101, `model/prop-steel-drum`)

Branch: `verify/prop-steel-drum` = base `d3973a5` (PR #143 merge; PR #101 base is `0ffae38`, 5 commits behind) + PR #101 head `5804856` merged `--no-ff` (merge `4ea35bf`); only conflict `COORDINATION.md` (kept base lines + PR line). Adds this report, one `COORDINATION.md` line, 21 screenshots and `web/props_verify_test.html` (prop list entries `prop-floodlight`, `prop-sandbag-stack` and `prop-wood-crate` skipped on this branch + `prop-steel-drum`; new file on the verify branch only, no base game file edited); not merged.

Status: **ISSUES**. The file contract passes: 10 PR files, GLB 165,048 B / SHA, manifest 74 -> 75 with entry `prop-steel-drum` bytes 165,048, spec check PASS 1/1, node tests 7/7 files 29 PASS 0 FAIL, 3 nodes with the exact names, 2 draws, 2 materials, 956 paint + 956 ink = 1,912 tris, 11 parts / 11 hull / 0 detail, 11/11 AABBs match the spec (max dev 3.8e-8 m), one 1024 atlas (11 tiles, 100 colours), ink 0.008 m (11 closed inward shells, 0 bad edges, growth median 10.75 mm, max 11.43 mm), paint bounds x -0.29..0.29 y 0.00..0.90 z -0.29..0.29, grounded min y 0.000, prop id already wired in base `web/model_pack.js` line 106, prop-list test page 12/12 PASS, live cost +2 calls / +1,912 tris, prop 42x68 px beside the 49x146 px player. It is **ISSUES** because the critic's four P1 findings are real in the artifact and were not fixed by PR #101, and three of them are visible in the real render:
- **P1-1 atlas near-black (hard gate):** 597 px luma < 20 (min 12.00, all colour (12,12,12)) in the `Bung_Cap` tile (bbox x 545..610, y 405..470); 2,468 px < 24 (1,830 px (19,23,26) luma 22.4 in `Drum_Body`, 597 + 41 px (21,21,20) in `Bung_Cap`), 6,807 < 30, 40,193 < 36. In the render the prop reads dark: by noon 46.0% of its pixels are < 30 (median 32.8, p10 5.5, mean 43.8) against a background median of 82.0; the near-black bung socket reads as a dark patch on the flush cap in the lid closeup (the bung is about 4x4 px at gameplay size and is not separately readable).
- **P1-2 UV box mapping:** every one of the 11 parts uses box UV (`style="box"`, the `cyl` branch at `build_prop_steel_drum.py:316` is unused). Re-measured per band: `Drum_Body` 3 bands each cover **2.83 tile widths around** the drum (sum |du| 1.0607 / tile 0.375; v per quad 0.32-0.35); each rim/hoop and the lid side covers **2.83 tile widths around** with **v 1.00 tile height per quad** (24 tile heights over 24 quads). Per-part UV area 399.0% (Bung_Cap) to 468.3% (handles) of its own tile (mean 441%, critic 439.7%). In the render the repeats show in closeups: the same orange rust blotches/streaks and vertical shade bands repeat about 3x around the drum, box-projection quadrant changes make hard vertical seams, and every rim/hoop repeats its rolled-lip band 2.83x around; the body texel density is coarse up close. At gameplay distance (42x68 px) the repeats read as generic rust patches.
- **P1-3 same-facing coplanar faces at y = 0.90:** **10,030.9 mm² in 3 part pairs** (`Lid`/`Lid_Handle_B` 3,980.1, `Lid`/`Lid_Handle_A` 3,980.1, `Bung_Cap`/`Lid` 2,070.7) - the bung top cap and both handle top faces are flush with the lid top; independent re-measure matches the critic to 0.1 mm². In the render this is **visible** in the closeup, lidclose and top review shots: the flush handle at the lid edge shows a jagged, stair-stepped overlap on the lid top (a light handle-tile wedge cutting across the dark lid top with a black sawtooth comb edge, plus a dark jagged patch by the flush bung), because lid and handle/bung paint faces (and their ink shells at y = 0.908) share one plane. At gameplay distance (42x68 px) it is sub-pixel and not visible. The 2 opposite-facing contact pairs (453,451.0 mm²; `Drum_Body`/`Rim_Top` 243,497.0 at y 0.82 and `Lid`/`Rim_Top` 209,954.0 at y 0.86) are hidden interior contacts (accepted).
- **P1-4 shape honesty:** `Bung_Cap` (y 0.87..0.90) and both handles (y 0.87..0.90) sit inside the lid (y 0.86..0.90), tops flush at y 0.90; 38/44 = 86.4% of the bung tris and 78.8% (critic; 75.0% own ray sample) of each handle's tris are hidden. Each handle has 6/28 verts outside the lid disc radius 0.26 (max r 0.2715) and floats **10.00 mm** above the rim top (handle bottom 0.87 vs rim top 0.86). The label plate (x ±0.10, y 0.43..0.69, z -0.285..-0.255) crosses `Hoop_Mid` (y 0.40..0.44) and `Hoop_Upper` (y 0.575..0.605): hoop front vertices at (0, 0.44, -0.29), (0, 0.575, -0.29) and (0, 0.605, -0.29) poke 5 mm through the plate front face (z = -0.285); the plate's back edge is as little as 1.58 mm off the drum. **Visible in the render:** the front, labelclose and closeup shots show `Hoop_Upper` cutting a grey-and-rust rectangular band with black ink borders across the plate about one third down, and `Hoop_Mid` clipping the plate's bottom edge - the label plate looks sliced by two hoops. The lid reads flat: the bung is not readable as a raised cap (dark patch on the lid), and the handles read as flat outlined straps/tabs at the lid edge (the overhang shows as a small tab over the rim in the top and lidclose shots). The fix needs a spec change (raise the bung and handles to y 0.90..0.93 or recess the lid, pull the handle ends inside r 0.26, move the plate between hoops or curve it).
Night 0.86 is black: prop median 0.0, mean 0.9, p90 2.9, **max 19.8**, 100% < 30 in the gameplay view; review night closeup mean 1.5, p90 5.3, max 38.2, 99.98% < 30. The day side and back views are dark too (side full frame 75.4% < 30; noon gameplay 46.0% < 30). Stale "not in `web/model_pack.js` yet" text remains in README line 233 and spec line 3; 7 of 11 spec tri rows differ from the build; build scripts load a missing `strip_glb_extras.py`.

### Files, PR head, checks
| Item | PR | PR head | GLB bytes | Tris (paint + ink) | SHA-256 |
|---|---|---|---|---|---|
| prop-steel-drum | #101 | `5804856` | 165,048 | 956 + 956 = 1,912 | `d3d38e8972dbc75a6362e8cefc7758db5d8dfb383267ed106052e599169c7f8b` |

- PR #101 = 10 files, +1,235 -0 (`model/prop-steel-drum` confirmed in the PR): `COORDINATION.md` (+1), `models/README.md` (+32), `models/manifest.json` (+5), `models/prop-steel-drum/prop-steel-drum.glb` 165,048 B, `prop-steel-drum.blend` 159,603 B, `prop-steel-drum-paint.png` 34,705 B, `build/{apply_docs,build_prop_steel_drum,layout,paint_atlas}.py` (+117/+620/+106/+354). Merge-base diff vs base = these 10 files, no web files. PR base `0ffae38` (5 commits behind base `d3973a5`); merged cleanly with only the `COORDINATION.md` conflict; the PR's own COORDINATION.md (295 lines) would have dropped base lines 295-297, the merge keeps all base lines.
- GLB 165,048 bytes, SHA-256 equal to the PR body and the ticket; JSON chunk 3,800 B, BIN 161,220 B; generator `Khronos glTF Blender I/O v5.2.40`; `extensionsUsed` = `KHR_materials_specular` only (no Draco/meshopt); 1 scene, 9 accessors, 10 bufferViews, 1 image, 1 texture, 0 skins / 0 animations / 0 cameras / 0 lights. Embedded PNG 34,705 B, SHA-256 `9d2b0acfe6325de10d845118748b83874d28b3d83be2ed3aadae3d90d878d2c5` = `models/prop-steel-drum/prop-steel-drum-paint.png` (byte-identical).
- `models/manifest.json` parses; entry `prop-steel-drum` `file prop-steel-drum/prop-steel-drum.glb`, `bytes 165048`, sorted after `prop-quarantine-barricade` (models 74 -> 75). `models/README.md` adds the Steel drum row (0.58 m across x 0.90 m tall) and a paragraph (11 parts, 2 draws, 2 materials, atlas, nodes, bounds, tri rebalance, SHA; notes the night raid sheet `night_raid_sheet.webp` is absent). README line 233 "New prop id, not in `web/model_pack.js` yet" and spec line 3 are stale: base `web/model_pack.js:106` has `steel_drum: 'prop-steel-drum'` in `MODEL_IDS.nightProps`; `web/game.js:425` preloads `...Object.values(MODEL_IDS.nightProps)`; `web/game.js:8083` calls `recordModelGroupSources('nightProp', MODEL_IDS.nightProps)`; `tests/js/model_slots_test.mjs:33` asserts 7 night props wired. No game code places night props yet. README line 245 "one merged shell over the 11 hull parts" is one ink mesh with 11 closed shells; no blank line before `## Buildings` (line 260). The spec is a base file (not edited by the PR): "Sheet traps" repeats "Every rim and hoop is Ø0.58 m..." 6 times (lines 57-62), its 4 Done-when boxes are unchecked, line 42 ink material (0.95 / 0.10 / `Col`) differs from the style rule, and the part-table tri rows (200 / 96 / 72 / 96 / 72 / 96 / 112) differ from the build.
- `python3 tools/check_model_spec.py models/specs/prop-steel-drum.md`: `PASS prop-steel-drum`, `1/1 specs pass`, exit 0.
- `node tests/js/*.mjs`: 7/7 files exit 0 (29 PASS, 0 FAIL: base_house_barricade_test 4, base_house_glb_swap_test 1, base_house_raid_test 4, base_piece_dropin_test 7, model_slots_test 6, start_route_test 1, weapons_test 6). No per-prop test exists.
- GLB structure: 3 nodes (`PropSteelDrum_Root` children `[PropSteelDrum_ink, PropSteelDrum_Paint]`), 2 meshes / 2 primitives = **2 draws**, **2 materials**, 0 skins / 0 animations / 0 cameras. `PropSteelDrum_Paint` 956 tris (1,500 verts; POSITION, NORMAL, TEXCOORD_0, COLOR_0), `PropSteelDrum_ink` 956 tris (1,720 verts; POSITION, NORMAL, TEXCOORD_0, no COLOR_0). `COLOR_0` 3 unique values over 1,500 verts (critic counts 626 / 240 / 634).
- Nodes/extras: root `style=painted-ink-v1`, `prop_steel_drum_slug=prop-steel-drum`, `source_mesh_count=11`, `source_tris=956`, `source_bounds=[-0.29,0.0,-0.29,0.29,0.90,0.29]`, `paint_parts` 11 rows (sum 956), `hull_skips=[]`, `dropped_parts=[]`, `ink_thickness=0.008`; ink node `hull_parts` 11 rows (sum 956), `audit_role=ink`, `ink_thickness=0.008`; scene `audit_class=prop`, `audit_size_m=0.58,0.58,0.90`, `audit_expected_parts` (11 names).
- Parts: 11 paint components, 500 welded verts, 956 tris; every component's size and centre match the spec table (max deviation 3.8e-8 m). Tris per part (spec row -> built): `Drum_Body` 200 -> 188, `Rim_Bottom` 96 -> 92, `Hoop_Lower` 72 -> 92, `Hoop_Mid` 96 -> 92, `Hoop_Upper` 72 -> 92, `Rim_Top` 96 -> 92, `Lid` 112 -> 96, `Bung_Cap` 44 -> 44, `Label_Plate` 64 -> 64, `Lid_Handle_A/B` 52 -> 52 each; 7 of 11 rows differ, total 956 = spec 956 (README and `layout.py:12-19` document the closed-prism rebalance).
- Bounds: paint x -0.2900..0.2900, y 0.0000..0.9000, z -0.2900..0.2900 (min y 0.000 = grounded); ink x ±0.29813, y 0.0000..0.9080, z ±0.29813 (+8.13 / +8.00 / +8.13 mm shell, matches class ink 0.008 m).
- Materials: `mat_prop-steel-drum` (atlas, roughness 0.95, metallic 0, KHR specularFactor 0.2, doubleSided true, no emissive); `ink` (#2A1C14 linear, metallic 0, roughness default 1.0, KHR specularFactor 0, single-sided, no COLOR_0). Same style-gate deviation as the earlier props (spec text asks 0.95 / 0.10 / `Col` on ink; README documents it).
- Ink shells: 956 tris, 500 welded verts, 11 closed shells (1,434 edges, 0 bad edges), all inward (volumes -0.209995 body, -0.013066, -0.012328, -0.015089, -0.012328, -0.015089, -0.012434 lid, -0.000189 bung, -0.002563 plate, -0.000367, -0.000367 handles; total -0.293815 m³). Growth (nearest paint surface, 500 welded verts): min 0.09, p10 1.85, median 10.75, p90 10.95, max 11.43 mm; 24 welded verts grounded at y = 0.000 (none below). Ink 8 mm shells are thick on the 30 mm hoops/bung/handles (46 mm) and 40 mm rims/lid (56 mm).

### Atlas audit
- Embedded PNG = PR PNG byte-identical; 1024x1024 RGB; 100 colours; luma 12.00..210.77, mean 73.47; background (58,68,72) = body #3A4448; 11 tiles (Drum_Body 384 px, Lid 256, Label_Plate 192, Rim_Bottom/Rim_Top/Hoop_Lower/Hoop_Mid/Hoop_Upper 128 px, Bung_Cap + 2 handles 96 px), min gutter 4 px, no tile-to-tile contact; 3,350 px spill 1-2 px outside tile rects into the gutters (3,342 at 1 px, 8 at 2 px).
- Global: **597 px < 20** (all (12,12,12), bbox x 545..610, y 405..470, all inside the `Bung_Cap` tile), **2,468 px < 24** ((19,23,26) 1,830 px, (12,12,12) 597, (21,21,20) 41), **6,807 px < 30**, **40,193 px < 36**. 0 px < 20 outside tile rects.
| Tile | Rect (x0,y0,x1,y1) | luma min / med / max | colours | <20 | <24 | <30 | <36 |
|---|---|---|---|---:|---:|---:|---:|
| Drum_Body | 2,2,386,386 | 22.37 / 61.44 / 171.44 | 26 | 0 | 1,820 | 1,820 | 33,797 |
| Rim_Bottom | 266,390,394,518 | 29.44 / 97.89 / 169.23 | 12 | 0 | 0 | 190 | 190 |
| Hoop_Lower | 846,2,974,130 | 33.36 / 106.01 / 175.65 | 12 | 0 | 0 | 0 | 185 |
| Hoop_Mid | 2,390,130,518 | 33.36 / 109.86 / 175.65 | 12 | 0 | 0 | 0 | 176 |
| Hoop_Upper | 134,390,262,518 | 33.36 / 112.43 / 175.65 | 12 | 0 | 0 | 0 | 163 |
| Rim_Top | 398,390,526,518 | 29.44 / 97.52 / 169.23 | 12 | 0 | 0 | 159 | 159 |
| Lid | 390,2,646,258 | 31.30 / 84.81 / 170.24 | 17 | 0 | 0 | 0 | 189 |
| Bung_Cap | 530,390,626,486 | **12.00** / 48.78 / 131.15 | 11 | **597** | 638 | 4,437 | 4,437 |
| Label_Plate | 650,2,842,194 | 63.60 / 168.57 / 210.77 | 19 | 0 | 0 | 0 | 0 |
| Lid_Handle_A | 630,390,726,486 | 29.44 / 99.53 / 210.22 | 12 | 0 | 0 | 30 | 30 |
| Lid_Handle_B | 730,390,826,486 | 29.44 / 88.95 / 210.22 | 12 | 0 | 0 | 27 | 27 |
- Critic P1-1 re-measured directly (exact match): 597 px < 20, min 12.00, (12,12,12); 2,468 < 24; 6,807 < 30; 40,193 < 36; 3,350 px spill.

### UV audit (paint: triangle UV area < 1e-9; ink: flat HullPart UV)
| Mesh | Tris | Zero-area UV | UV area | Note |
|---|---|---|---|---|
| PropSteelDrum_Paint | 956 | 0 | 1.5073 (sum of per-part UV areas; 399.0%-468.3% of each part's own tile, mean 441%) | all 11 parts `style="box"`; 0 out-of-own-tile tris |
| PropSteelDrum_ink | 956 | 956 (flat HullPart, by design) | 0 | 11 unique u = k/255, v = 1.0; fill style, not sampled |

- Geometry zero-area tris: 0 on both meshes. Each part's UV bbox lies inside its own tile rect (e.g. Drum_Body u 0.0020..0.3770, v 0.0020..0.3770 = its 384 px tile; Label_Plate u 0.6348..0.8223, v 0.0020..0.1895 = its 192 px tile).
- UV around, re-measured per band (sum |du| over the 24 side quads / tile width; v span per quad / tile height):
  - `Drum_Body`: band y 0.02..0.28, 0.28..0.56, 0.56..0.82: 24 quads each, sum |du| 1.0607 = **2.83 tile widths around** per band (u from x for 12 faces, z for 12); v per quad 0.32-0.35 tile height.
  - `Rim_Bottom`, `Hoop_Lower`, `Hoop_Mid`, `Hoop_Upper`, `Rim_Top`: 24 quads, sum |du| 0.3536 = **2.83 tile widths around**; **v 1.00 tile height per quad** (24 tile heights over 24 quads).
  - `Lid` side: 24 quads, sum |du| 0.7071 = **2.83 tile widths around**; v 1.00 tile height per quad.
  - `Bung_Cap` 8-gon chamfer: 2.48 / 3.20 tile widths around; v 0.50 per quad. `Label_Plate` box sides: 3.39-4.00 tile widths, v 0.03-0.46 per quad.
- `build_prop_steel_drum.py:316` sets `cyl = kind == "prism" and prm.get("style") == "cyl"`; all 11 parts in `layout.py` use `style="box"` (11 matches, 0 `cyl`), and the `cyl` branch only handles axis z/x, not axis y.

### Geometry findings, re-measured directly on the GLB
- **Same-facing coplanar (P1-3): 10,030.9 mm² in 3 part pairs**, all exposed at y = 0.90: `Lid`/`Lid_Handle_B` 3,980.10 mm² (8 tri pairs), `Lid`/`Lid_Handle_A` 3,980.10 mm² (8 tri pairs), `Bung_Cap`/`Lid` 2,070.72 mm² (10 tri pairs). Exact match to the critic.
- **Opposite-facing coplanar contacts (accepted, hidden): 453,451.0 mm² in 2 pairs**: `Drum_Body`/`Rim_Top` 243,496.96 mm² at y = 0.82, `Lid`/`Rim_Top` 209,954.01 mm² at y = 0.86.
- **Shape honesty (P1-4):** `Lid` x/z ±0.26, y 0.86..0.90, r max 0.26; `Bung_Cap` x 0.11..0.17, y 0.87..0.90, z 0.07..0.13 (rmax 0.2069); `Lid_Handle_A` x -0.19..-0.05, y 0.87..0.90, z 0.16..0.20 and `Lid_Handle_B` x 0.05..0.19, y 0.87..0.90, z -0.20..-0.16. Both handles: 6/28 unique verts outside r 0.26, max r 0.2715, min y 0.8700 = float **10.00 mm** above the rim top (0.86). `Label_Plate` x ±0.10, y 0.43..0.69, z -0.285..-0.255. `Hoop_Mid` front verts (0, 0.44, -0.29) inside the plate span; `Hoop_Upper` front verts (0, 0.575, -0.29) and (0, 0.605, -0.29) inside the plate span; all three are 5 mm in front of the plate front face (z = -0.285). Plate-to-drum back-edge gap: min 1.58 mm (x ±0.096, y 0.438 / 0.682), max 23.97 mm; 14/34 plate verts inside the drum (critic).
- **Hidden tris:** own ray-sample (a tri is hidden when 4 face samples are blocked by another part): `Bung_Cap` **38/44 = 86.4%** (exact match), `Lid_Handle_A/B` 39/52 = 75.0% each (critic 41/52 = 78.8%), `Drum_Body` 44/188, `Label_Plate` 25/64; own total 389/956 = 40.7% vs critic 284/956 = 29.7% (triangulation/sampling difference on the solid hoop discs and plate; critic's per-part list quoted in the notes).

### Browser check (390x844, cloud preview, local server of the merged branch, `?verify=sd3`)
- Fresh load: `modelPack.report()` manifest loaded, `prop-steel-drum` listed and loaded, `failed: []`; served `/web/model_pack.js` line 106 has `steel_drum: 'prop-steel-drum'`. `modelPack.load('prop-steel-drum')` returns the preloaded template (Scene > `PropSteelDrum_Root` > `PropSteelDrum_ink` + `PropSteelDrum_Paint`, 2 meshes, 1,912 tris); `modelPack.peek('prop-steel-drum')` returns the template scene (cloned with `.clone(true)`). No game code places night props yet, so the prop was inserted at runtime; no base game file changed. Boot marks: title 2.9 s, peds 14.8 s, glb-instanced 34.6 s (the full boot takes about 35 s; placing the prop before boot finishes puts it on the pre-bake ground height, so it was re-seated after boot).
- Verifier test page (`web/props_verify_test.html`, verify branch only): `PROP_LIST` has 4 entries (`prop-floodlight`, `prop-sandbag-stack`, `prop-wood-crate`, `prop-steel-drum`: `slot: 'steel_drum'`, `draws: 2`, `paintTris: 956`, `inkTris: 956`, `parts: 11`, `inkThickness: 0.008`, `atlasPx: 1024`, bounds x ±0.29 y 0.00..0.90 z ±0.29, materials `['mat_prop-steel-drum','ink']`, mesh names `['PropSteelDrum_Paint','PropSteelDrum_ink']`, root `'PropSteelDrum_Root'`). Entries missing from the branch manifest are SKIP. Result at 390x844: title PASS, **ALL PASS (12 PASS, 3 skipped)**: `MODEL_IDS.nightProps.steel_drum === 'prop-steel-drum'`; loads through modelPack (manifest loaded, listed true); 2 draw meshes; mesh names `PropSteelDrum_Paint` + `PropSteelDrum_ink`; 1912 tris = 956 paint + 956 ink; materials `ink`, `mat_prop-steel-drum`; static prop (0 skinned meshes, 0 clips); paint bounds x -0.29..0.29, y 0.00..0.90, z -0.29..0.29 (min y 0.0000); ink shell grows 0.0080 m on paint; root extras `style=painted-ink-v1`, `ink_thickness=0.008`, `source_mesh_count=11`. SKIP: floodlight, sandbag-stack, wood-crate are not in this branch's manifest (they have their own verify branches, PR #140, #145, #148). Test render 360x480: drum beside the 1.8 m orange post.
- Real game: entered play via `#survive-btn`; `setVeh('walk')`; `setPlayerPos(1109.9, -899.2)` (ground 1.4676 m, player height 1.8616 m at the photo-spot street corner); `camLook` yaw 0, pitch -0.08, zoom 1.9. Time pinned by resetting `survival.cycle` every 20 ms: noon 30.55 (`day01` 0.255, `timeOfDay` "Noon", HUD 12:07 Noon) and night 103.2 (`day01` 0.860, night progress 0.860, `timeOfDay` "Dusk", HUD 22:19 Night, Day 7 as in the floodlight, sandbag and wood-crate runs). Needs held.
- Prop placement: map (1110.969, -900.512) -> world (1110.969, 1.4804, 900.512), **1.40 m ahead and 0.95 m to the camera-right** of the player (player world (1109.9, 1.4676, 899.2); camera forward horizontal (0.958, 0.287), right (-0.287, 0.958)), grounded on `groundAt`; `rotation.y = 1.730` rad (front -Z at base yaw 1.280 rad + 0.45 rad, a 3/4 view with the label toward the camera side). Same spot for day, night, masks and all review-camera shots.
- Live cost (root visible vs hidden, same camera, `renderer.info.render`): calls 119 vs 117 (**+2 calls**), triangles 1,336,161 vs 1,334,249 (**+1,912**). Matches 2 draws / 1,912 tris.
- Capture methods: day/night/mask canvases are `renderer.render(scene, camera)` + `toDataURL` at 390x844 (game camera, 70 fov); `scale` and `night-page` are Playwright screenshots at 390x844 with HUD; closeups (`closeup`, `front`, `back`, `top`, `lidclose`, `contact`, `labelclose`, `side`, `night-closeup`, `night-front`, zooms) use a review `PerspectiveCamera` in the same live scene, renderer and lighting (far 2,500, fov 35 or 40) and are supplementary evidence, not gameplay-camera views. Masks use each mesh's own material side (ink FrontSide, paint DoubleSide), rendered through layers on a separate 390x844 canvas: prop mask **2,703 px = 2,541 paint (94.0%) + 162 ink (6.0%)**.

### Pixel numbers (gameplay camera, 390x844; noon 30.55, night 103.2; day and night camera identical at (1103.00, 3.41, 897.14))
| Mask / frame | Pixels | Luma median | mean | p10 | p90 | min | max | < 30 | > 110 |
|---|---|---|---|---|---|---|---|---|---|
| Prop, day (all 2,703 px) | 2,703 | 32.8 | 43.8 | 5.5 | 98.0 | 0.0 | 177.9 | 1,244 (46.0%) | 200 (7.4%) |
| Paint, day | 2,541 | 33.8 | 44.9 | 5.8 | 100.0 | 0.0 | 177.9 | 1,136 (44.7%) | 199 (7.8%) |
| Ink, day | 162 | 19.1 | 26.2 | 1.7 | 50.4 | 0.0 | 174.9 | 108 (66.7%) | 1 (0.6%) |
| Prop, night (all 2,703 px) | 2,703 | 0.0 | 0.9 | 0.0 | 2.9 | 0.0 | 19.8 | 2,703 (100.0%) | 0 |
| Paint, night | 2,541 | 0.0 | 0.8 | 0.0 | 2.8 | 0.0 | 19.8 | 2,541 (100.0%) | 0 |
| Ink, night | 162 | 1.2 | 2.7 | 0.0 | 7.8 | 0.0 | 16.9 | 162 (100.0%) | 0 |
- Mask bboxes: prop x 240..281, y 397..464 = **42 x 68 px** (2,703 px); player x 169..217, y 341..486 = **49 x 146 px** (4,732 px). Height ratio 68/146 = 0.466 vs real 0.90/1.86 = 0.484, as expected at the same depth band. Background ring 20 px left/right of the prop bbox (n = 4,320): day median 82.0, mean 106.1, p10 81.1, p90 152.0, min 50.7, max 155.0, 0 px < 30; night median 10.7, mean 14.0, p10 2.0, p90 32.8, max 37.2, 84.6% < 30.
- Review shots, whole frame (390x844): `closeup` median 36.8, mean 54.6, p90 124.7, 41.8% < 30, 13.6% > 110; `front` median 51.9, mean 62.1, p10 7.0, p90 138.7, 34.6% < 30, 19.7% > 110; `labelclose` median 102.6, mean 110.0, p10 35.1, p90 177.9, 7.7% < 30, 49.2% > 110; `lidclose` median 64.3, mean 62.8, 20.1% < 30; `top` median 81.1, mean 65.6, 23.7% < 30; `contact` median 72.0, mean 59.9, 34.4% < 30; `side` median 5.5, mean 31.9, **75.4% < 30**; `back` median 77.9, mean 58.4, p10 0.0, p90 129.2, 44.7% < 30. Night: `night-closeup` median 0.0, mean 1.5, p90 5.3, max 38.2, 99.98% < 30 (329,084 of 329,160 px); `night-front` median 0.0, mean 0.8, p90 1.7, 99.7% < 30.
- The prop reads dark by day: 46.0% of its gameplay pixels are < 30 and its median (32.8) is far below the sunlit background (82.0); only 7.4% of its pixels are > 110 (the label plate, top rim highlights and the brightest rust/steel bands).

### Art judgement
- Reads as an upright 200 L steel drum: 24-sided body Ø0.56 x 0.80 m, bottom rim, 3 rib hoops and top rim Ø0.58, lid Ø0.52 on the top rim (top at y 0.90), blank label plate on the front, rust streaks/dents/scratches painted, bold ink outlines (6.0% of prop pixels). In the test render (bright studio light) it clearly reads as a ribbed steel drum with orange rust and a pale label. In the noon game view (42x68 px) the silhouette, 4 ribs/hoops, dark body, orange rust accents and the pale label plate read as a rusted barrel; the player (49x146 px) is about twice the drum's height, correct for 0.90 m vs 1.86 m.
- Colour: in game lighting the body does not read as blue-grey #3A4448 - it reads near-black/dark brown with bright orange-red rust; the rust orange is saturated and blocky up close. 46.0% of gameplay prop pixels are < 30 (vs 23.5% for the wood crate and far worse than the sandbag); the label plate is the only large bright area (labelclose 49.2% > 110). Rust blobs/bands repeat ~3x around the drum (P1-2) and box-projection seams cut vertical shade steps; at gameplay size the repeats read as generic rust patches.
- P1-1 near-black (atlas confirmed; render effect: dark prop): 597 px < 20 (min 12.00) in the `Bung_Cap` tile, 2,468 < 24 (body hatch 1,830 px at luma 22.4). In the render the bung's near-black socket and hatch lines sit on an already dark body: in `lidclose`/`top` the bung reads as an almost black patch on the lid; at 42x68 px it is ~4x4 px and not separately readable. The dark atlas is a large part of the 46% < 30 day result.
- P1-3 coplanar (confirmed, **visible in closeup/top**): at y = 0.90 the lid top faces coincide with the bung and both handle tops; the ink shells of lid and handle/bung also coincide at y = 0.908. In `lidclose` (and the 3x `lid-handle-zoom`), the handle at the lid edge shows a jagged stair-step overlap: a light handle-tile wedge cutting across the dark lid top with a black sawtooth comb edge, and a dark jagged patch near the bung; in `top` the same serrated dark seam shows at the lid edge. This is a real depth-fight artifact of the coplanar faces, not ink styling. At gameplay distance it is sub-pixel.
- P1-4 shape (confirmed, **visible in front/labelclose/closeup**): the label plate is sliced by `Hoop_Upper` (a grey-and-rust rectangular band with black ink borders across the plate about one third down, reading like a slot cut in the plate) and clipped at the bottom by `Hoop_Mid`; the plate looks broken and busy, not a clean blank label. The bung and both handles are flush with the lid top (86.4% / 78.8% of their tris hidden): the bung does not read as a raised cap, and the handles read as flat outlined straps at the lid rim, not lift handles; the handle overhang shows as a small tab over the rim, the 10 mm float is hidden from above. `lid-handle-zoom` and `label-zoom` show both defects at 2-3x.
- Night: black. Gameplay view median 0.0, mean 0.9, max 19.8, 100% < 30; review closeup mean 1.5, max 38.2, 99.98% < 30. Silhouette only (drum shape and top rim barely read against the dusk road/sky); no paint, rust, ribs or label read. Slightly darker than the wood crate (max 22.4) and closer to the floodlight.
- Lid and contact: the lid tile's concentric rings and 4 dark circles read as dented rings/depressions; the lid sits on the top rim with no gap or z-fight at the rim, and the bottom rim sits cleanly on the ground in `contact` (no gap, no floating, grounded y = 0). No see-through or holes in the body; hoops read as solid ribs.
- Back/end: the back and side views are strongly shadowed (side full frame 75.4% < 30, back 44.7% < 30): the drum reads as a dark ribbed silhouette with orange rust streaks and rim highlights; the back view is mostly black drum, sky and ground.

### Issues and notes
1. **Atlas hard gate FAIL - near-black pixels (critic P1-1, confirmed in the atlas; dark prop in the render).** 597 px luma < 20 (min 12.00, all (12,12,12)) in `Bung_Cap` (bbox x 545..610, y 405..470; source `paint_atlas.py` `paint_bung` `deep = (12,12,12)`); 2,468 px < 24 (1,830 px (19,23,26) luma 22.4 in `Drum_Body` hatch, 597, 41 px (21,21,20)); 6,807 < 30; 40,193 < 36. Render: noon gameplay prop 46.0% < 30, median 32.8; near-black bung socket visible on closeup. Fix: lift the bung `deep` to luma >= 24 (e.g. (30,30,28)) and the body hatch to >= 24; lift the body tile's dark values overall.
2. **UV mapping - box UV on 24-sided vertical parts (critic P1-2, confirmed in file; visible in closeups).** Every part `style="box"`; `cyl` branch unused (`build_prop_steel_drum.py:316`) and only handles axis z/x. `Drum_Body` 3 bands x 2.83 tile widths around; all 5 rims/hoops + lid side 2.83 tile widths around with v 1.00 per quad; per-part UV area 399.0%-468.3% of own tile. Render: repeated rust blotches/bands ~3x around, hard vertical seams at box quadrant switches, coarse texels; not obvious at gameplay size. Fix: add an axis-y wrapped branch (u around the section, v along the axis) and use it for `Drum_Body`, the rims, hoops and lid side; keep box UV for the caps, label front, bung top and handle tops.
3. **Same-facing coplanar faces on the lid top (critic P1-3, confirmed; visible z-fight in closeup/top).** 10,030.9 mm² in 3 pairs at y = 0.90 (`Lid`/`Lid_Handle_A` 3,980.1, `Lid`/`Lid_Handle_B` 3,980.1, `Bung_Cap`/`Lid` 2,070.7); plus opposite-facing contacts 453,451.0 mm² hidden (accepted). Render: jagged sawtooth overlap at the flush handle and a dark jagged patch at the bung in `lidclose`/`top` (also ink shells coplanar at y 0.908); sub-pixel at gameplay size. Fix: raise the bung and handles above the lid top (see 4) or lower them below it.
4. **Shape honesty (critic P1-4, confirmed; visible in front/labelclose/closeup).** Bung and handles buried in the lid (y 0.87..0.90 vs lid 0.86..0.90; 86.4% / 78.8% hidden) -> read flat; handle outer corners overhang the lid disc to r 0.2715 (6/28 verts) and float 10.00 mm above the rim top; label plate crosses `Hoop_Mid` and `Hoop_Upper` (front verts poke 5 mm through the plate at z = -0.29 vs plate front -0.285), plate back edge as little as 1.58 mm off the drum -> plate visibly sliced by two grey/rust hoop bands. Needs a spec change: raise the bung and handles to y 0.90..0.93 (or recess the lid), pull the handle ends inside r 0.26, move the plate between hoops (e.g. y 0.44..0.575) or curve it to the drum.
5. **Night readability.** Night 0.860: prop median 0.0, mean 0.9, 100% < 30, max 19.8; review closeup max 38.2, 99.98% < 30. Silhouette only; no game placement or light for `nightProps` yet.
6. **Day darkness and shadow side.** Noon gameplay: 46.0% < 30 (median 32.8, p10 5.5), only 7.4% > 110; review `side` 75.4% < 30; `back` 44.7% < 30; `closeup` 41.8% < 30. The dark body palette (#3A4448 body, #2E2E2C bung, dark lid rings) plus the sun angle makes half the drum near black; the label plate and rust carry the read. Placement should keep the label side lit/camera-facing.
7. **Spec tri table mismatch (P2-2).** 7 of 11 rows differ from the spec (Drum_Body 188/200, Rim_Bottom 92/96, Hoop_Lower 92/72, Hoop_Mid 92/96, Hoop_Upper 92/72, Rim_Top 92/96, Lid 96/112; total 956 kept); README and `layout.py:12-19` document the rebalance; the base spec table is stale. Spec "Sheet traps" repeats one line 6x (lines 57-62); Done-when boxes unchecked; line 42 ink material text differs from the style rule (deviation accepted and documented).
8. **Stale docs/scripts (P2-1, P2-3, P2-4, P2-6).** README line 233 and spec line 3 say "not in `web/model_pack.js` yet": base `model_pack.js:106` and `game.js:425`, `:8083`, `model_slots_test.mjs:33` wire all 7 night props (no placement code yet). README line 245 "one merged shell" = one ink mesh with 11 closed shells; missing blank line before `## Buildings` (line 260). `build_prop_steel_drum.py:611` loads `strip_glb_extras.py` from `HERE`, not in the PR or repo; `apply_docs.py:6` and `build_prop_steel_drum.py:25` set `REPO = HERE/../../skate-refs` (workspace layout, header line 19); `docs/MODEL_STATUS.md` has no steel-drum row and lines 3/7 still say 58 active / 23 reserved slots.
9. **Atlas packing/spill, hidden tris (P2-7, P2-9).** 11 tiles, min gutter 4 px, no tile contact; 3,350 px spill 1-2 px into the gutters (no tile-to-tile contact; accepted). Hidden tris: critic 284/956 = 29.7% (Bung_Cap 86.4%, handles 78.8% each, Label_Plate 45.3%, Hoop_Upper 29.3%, Drum_Body 26.6%, Hoop_Mid 23.9%, Hoop_Lower 21.7%, Rim_Bottom 10.9%, Rim_Top 4.3%, Lid 2.1%); own ray sample confirms Bung_Cap 86.4% exactly, handles 75.0%, own total 40.7% (method differs on the solid hoop discs and plate).
10. **Contract items that pass.** 165,048 B / SHA; 10 PR files; 3 nodes with exact names; 2 draws; 2 materials; 956 + 956 = 1,912 tris; 11 parts / 11 hull / 0 detail; 11/11 AABBs match the spec (<= 3.8e-8 m); ink 0.008 m (11 closed inward shells, 0 bad edges, 24 welded verts grounded, growth median 10.75 mm, max 11.43 mm); paint bounds exact and grounded y 0.000; 0 zero-area UV tris; 0 out-of-tile UV tris; COLOR_0 3 steps on paint only; ink style-gate material; embedded atlas = PR PNG; manifest entry bytes 165048; spec check PASS 1/1; node tests 7/7 files 29 PASS; live +2 calls / +1,912 tris; prop-list test page 12/12 PASS.

### Verdict
**ISSUES**. The file contract passes (165,048 B / SHA, 10 PR files, 3 nodes, 2 draws / 2 materials / 1,912 tris, 11 parts / 11 hull / 0 detail with 11/11 AABBs matching, one 1024 atlas, 0.008 m ink in 11 closed inward shells, grounded exact bounds, prop id already wired in `web/model_pack.js:106`, spec checker PASS 1/1, node tests 29 PASS, prop-list test page 12/12 PASS, live +2 draws / +1,912 tris). It is not PASS because the critic's four P1 findings are confirmed by an independent audit of the file and three of them show in the real render: the atlas has 597 px luma < 20 (min 12.00) in `Bung_Cap` and 2,468 px < 24, and the prop reads dark (46.0% of noon gameplay pixels < 30, median 32.8); the 24-sided vertical parts use box UV with the body, rims, hoops and lid side repeating 2.83x around (visible repeated rust and shade bands in closeups, mild at gameplay size); 10,030.9 mm² of same-facing coplanar faces sit at y = 0.90 on the lid top, and the flush handle/bung show a jagged sawtooth z-fight in the closeup and top shots; the bung and handles are buried flush in the lid, the handle corners overhang the lid and float 10 mm, and the label plate is visibly sliced by `Hoop_Upper` and `Hoop_Mid`. Night is black (100% < 30, max 19.8; closeup max 38.2), and the day shadow side is dark (side 75.4% < 30). The day game read is still a recognizable ribbed, rusted steel drum with a pale label plate, and the test render reads clearly. Secondary notes: stale "not in `web/model_pack.js` yet" in README and spec; 7 of 11 spec tri rows differ; build script loads a missing `strip_glb_extras.py`; `MODEL_STATUS.md` has no row. Not merged.

Shots (`models/screenshots/`): `steel-drum-verify-day.png` (noon, gameplay camera, drum beside player), `steel-drum-verify-day-zoom.png` (4x zoom of the drum in the day shot), `steel-drum-verify-scale.png` (browser page with HUD, 390x844, player and drum for scale), `steel-drum-verify-night.png` (night 0.860, gameplay camera), `steel-drum-verify-night-page.png` (browser page with HUD, 22:19 Night), `steel-drum-verify-night-closeup.png` (review camera 3/4, night), `steel-drum-verify-night-front.png` (front, night), `steel-drum-verify-closeup.png` (review camera 3/4, noon), `steel-drum-verify-front.png` (front, noon: label plate and hoops), `steel-drum-verify-back.png` (back 3/4, noon), `steel-drum-verify-top.png` (top 3/4: lid, bung, handles, hoops), `steel-drum-verify-lidclose.png` (lid closeup: flush handle/bung, z-fight), `steel-drum-verify-lid-handle-zoom.png` (3x crop of the lid closeup at the handle), `steel-drum-verify-contact.png` (low close: bottom rim, ground, body, hoops), `steel-drum-verify-labelclose.png` (label plate closeup, front), `steel-drum-verify-label-zoom.png` (2x crop: Hoop_Upper crossing the plate), `steel-drum-verify-side.png` (side: 2.83x bands, shadow side), `steel-drum-verify-mask-prop.png` (paint green / ink magenta mask, own-side materials), `steel-drum-verify-mask-player.png` (player mask), `steel-drum-verify-test-page.png` (verifier prop-list page, ALL PASS, 3 skipped), `steel-drum-verify-test-render.png` (test page render 360x480 beside the 1.8 m post).

### NOT VERIFIED
- `.blend` not opened; build scripts not run (`strip_glb_extras.py` is not in the repo; needs Blender 5.2); `audit_model.py` not run.
- Critic's numbers quoted, not re-measured here: hidden-tris per-part breakdown (29.7% total; own ray sample 40.7%, Bung_Cap 86.4% exact), `COLOR_0` step counts 626/240/634, plate verts inside the body 14/34, ink growth displacement max 0.0114 m. Re-measured directly: bytes/SHA, nodes, tris, bounds, part AABBs, UV zero-area, in-tile, UV area and per-band around coverage, ink shell closure/volume/growth, atlas luma and tile stats, spill, materials, extras, same-facing and opposite-facing coplanar overlap, shape numbers (flush heights, overhang, float, plate/hoop poke, plate gap), Bung_Cap hidden fraction.
- A fix pass on PR #101 (none exists at review) and the PR after a rebase: PR #101 was verified merged onto base `d3973a5` (its own base is `0ffae38`, 5 commits behind).
- Z-fighting with the ink hidden or in another renderer: not rendered. The coplanar defect was seen as z-fighting only in the review closeup/top shots (0.8-1.4 m, fov 35); at the gameplay camera (1.4 m, 70 fov, 42x68 px) it is not visible.
- Game placement by game code: no base code places night props yet; the prop was inserted at runtime via `modelPack.load`/`peek` clone at one street-corner spot (map 1110.969, -900.512, rot 1.730 rad), grounded on `groundAt` only; no collision, no night light/pool, no save/load.
- Review-camera closeups (`closeup`, `front`, `back`, `top`, `lidclose`, `contact`, `labelclose`, `side`, `night-closeup`, `night-front`, zooms) use a custom camera in the live game scene (far 2,500), not the gameplay camera or HUD; canvas day/night/mask shots use the game camera without HUD; `scale`, `night-page` and `test-page` are browser tab shots at 390x844.
- Real phone, other viewports, touch inputs, frame rate; live raid/night gameplay with the prop (no placement path); other times of day beyond noon 30.55 and night 103.2.
- The test page on base: `web/props_verify_test.html` exists only on the verify branch; on this branch the `prop-floodlight`, `prop-sandbag-stack` and `prop-wood-crate` entries are skipped because they are not in this branch's manifest (PR #97, PR #98 and PR #99 not merged).
- The other 5 props in the queue (tarped-crate #103, board-stack #105, planter-box #107, garden-plot #109, workbench-crafting #111): not started.
