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

Loop 12 complete; no code files changed. QA log updated on `qa/third-agent` on top of `a4cc444`; pushed with a new QA PR (old #26 merged). Next loop: fetch latest base, confirm no regressions, verify merged features on the phone preview and track any new PRs.## Verifier - 2026-12-17 - Raider-night-c rebuild (PR #95, `model/raider-night-c`)

Branch: `verify/raider-night-c` = base `c340af0` (PR #117 raider facing + clips) + PR #95 head `53392ef` merged `--no-ff` (merge `12c5ac4`; the first merge `ab1b26d` was on the older base `92cb5bb` and was merged again when base moved); only conflict `COORDINATION.md` (kept base lines + PR line). Adds only this report, one `COORDINATION.md` line and 11 screenshots; no model, web or data file edited; not merged.

Status: **ISSUES**. Model-level PASS on files/SHA/manifest, spec check, node tests, GLB structure, 0 zero-area paint UV tris on the 34 hull parts, paint lands, reads as Raider C from the spec (hood, cream mask with rust stripe, tan field jacket with olive pockets/knee patches, small pack with no bedroll, scoped bolt-action rifle), feet at ground 0.000 m at rest, 1.86 m scale, 17 clips in file and loaded. The two game-level issues from the first pass are **fixed upstream on base `c340af0` (PR #117)** and were re-checked live: (1) the actor now faces its target (holder rotation pi in `makeActorMesh()`, `face()` +Z convention kept; native yaw at the photo spot shows the front; no `face() + pi` in any shot); (2) the 17 clips are now bound (per-actor `AnimationMixer` with 17 actions; live raid actor 2 played Walk then Idle with animTime advancing; Point is wired to barrier hits). The actor still draws as shipped with no rebind: +5 calls, +7,128 tris. Remaining **model-level ISSUES**, the critic's shape note (audit PR #113) confirmed by measurement: the rifle sits in neither hand (right mitt 41.3 mm from the stock wrist, left mitt 469.5 mm from the fore-end; constant in Idle and Point), the rifle is tucked at the right hip and horizontal (muzzle 136 mm above the butt in Idle, not "muzzle down-forward"), Point aim lowers the muzzle 99 mm and moves it 162 mm left (down 15.7 deg, left 18.3 deg), the fore-end/barrel seam opens +12.8 mm in Point, the boots go below ground in Walk (-48.4 mm paint / -56.0 mm ink, every frame; in-game live worst vertex -57.4 mm), Point (-23.2 mm) and Idle (-5.5 mm; live -5.1 mm), and the atlas has 97 px with luma < 20 (min 8.0, muzzle bore).

### Files, PR head, checks
| Item | PR | PR head | GLB bytes | Tris (paint + ink) | SHA-256 |
|---|---|---|---|---|---|
| raider-night-c | #95 | `53392ef` | 685,816 | 3,564 + 3,564 = 7,128 | `3dd17679b55fd3500e17eb53f000e51cdfbe55197cd0e181435bc3c034d0d4e7` |

- PR #95 = 10 files, +2008 -0: `COORDINATION.md` (+1), `models/README.md` (+35), `models/manifest.json` (+5), `models/raider-night-c/raider-night-c.glb` 685,816 B, `raider-night-c.blend` 461,515 B, `raider-night-c-paint.png` 151,672 B, `build/{apply_docs,build_raider_night_c,layout,paint_atlas}.py` (+132/+1084/+124/+627). All 10 files present in the merge; no extra files.
- GLB 685,816 bytes, SHA-256 equal to the PR body and the ticket; embedded PNG 151,672 B equal to `models/raider-night-c/raider-night-c-paint.png`. `models/manifest.json` parses, 75 models, entry `raider-night-c` `file raider-night-c/raider-night-c.glb`, 685816. README Characters row lists raider-night-c (night raid variant C, scoped bolt-action rifle, 19 bones, 17 clips) and a raider-night-c paragraph (34 parts, 5 draws, 2 materials, atlas, clips, material note, SHA).
- `python3 tools/check_model_spec.py models/specs/raider-night-c.md`: PASS raider-night-c, 1/1 specs pass, exit 0.
- `node tests/js/*.mjs`: 6/6 exit 0 PASS (base_house_barricade_test, base_house_glb_swap_test, base_house_raid_test, base_piece_dropin_test, model_slots_test, weapons_test). No per-raider test exists.
- GLB structure: plain glTF 2.0 (`Khronos glTF Blender I/O v5.2.40`), `extensionsUsed` = KHR_materials_specular only (no Draco/meshopt), 26 nodes, 5 meshes / 5 primitives (**5 draws**), **2 materials**, 1 embedded PNG, 1 skin, **17 animations**.
- Nodes: `RaiderNightC_Root > RaiderNightC_Armature > [RaiderNightC_Body, RaiderNightC_Gear_Hood, RaiderNightC_Gear_Pack, RaiderNightC_Gear_Rifle, RaiderNightC_ink, 19 bones]`. Extras: Root `rider_slug raider-night-c`, `ink_thickness 0.012`, `detail_parts []`; ink `hull_parts` 34 rows, sum 3,564 tris. Ink bounds x -0.3833..0.3833, y 0.000..1.872, z -0.797..0.3422 (0.012-0.013 m shell, grounded min y 0.000).
- Materials: **no `emissiveFactor` on either material**. `mat_raider-night-c` (baseColorTexture = the 1024 atlas, roughness 0.95, metallic 0, KHR specularFactor **0.2**, doubleSided true) and `ink` (base #2A1C14, metallic 0, KHR specularFactor **0**, roughness default **1.0**, doubleSided default false = backface culling on, no COLOR_0).
- Skin: `RaiderNightC_Armature`, 19 joints with the exact names (hips, spine, chest, neck, head, shoulder.L/R, upper_arm.L/R, lower_arm.L/R, hand.L/R, upper_leg.L/R, lower_leg.L/R, foot.L/R); `.L` = -X, `.R` = +X. Weights: 0 unweighted verts, max 2 influences in all 5 meshes. Joints used: Body 17, Gear_Hood 3, Gear_Pack 2 (chest, spine), Gear_Rifle 5 (chest, hand.L, hand.R, hips, spine), ink 17. Paint COLOR_0 = 3 value bands (1.0 / 0.60,0.52,0.42 / 0.27,0.18,0.12); ink has no COLOR_0.
- Paint bounds: Body x -0.37..0.37, y 0.000..1.770, z -0.18..0.19; Gear_Hood x -0.15..0.15, y 1.51..1.86, z -0.13..0.18; Gear_Pack x -0.15..0.15, y 1.08..1.44, z -0.19..0.32; Gear_Rifle x 0.082..0.2825, y 0.885..1.138, z -0.785..0.33. Overall = spec Bounds/collision box x -0.37..0.37, y 0.00..1.86, z -0.785..0.33 (depth 1.115 m with the rifle). Front -Z (`Mask_Face` at z -0.13..-0.09, pack back at +0.32, muzzle at z -0.785).
- Tris by mesh (verts/tris): Body 2573/2680 (18 parts: Head 300, Neck 52, Torso 220, Trousers_Waist 160, Thigh 140 x2, Shin 130 x2, Boot 170 x2, Mits 120 x2, Jacket_Body 320, Jacket_Hem 48, Sleeve_Upper 120 x2, Sleeve_Fore 110 x2); Gear_Hood 364/272 (Hood_Crown 140, Hood_Collar 48, Mask_Face 36, Mask_Strap 24 x2); Gear_Pack 262/224 (Pack_Body 160, Straps 32 x2); Gear_Rifle 641/388 (R_Butt_Stock 48, R_Stock_Wrist 40, R_Receiver 56, R_Fore_End 60, R_Barrel 64, R_Muzzle 32, R_Magazine 40, R_Scope 48); ink 2586/3564. Paint attributes: POSITION, NORMAL, TEXCOORD_0, COLOR_0, JOINTS_0, WEIGHTS_0.
- Gear placement (from component bounds): hood + mask at y 1.51..1.86; pack body x -0.15..0.15, y 1.08..1.44, z +0.19..+0.32 (small, no bedroll); rifle x 0.082..0.2825 (right side), y 0.885..1.138 (hip/waist height), z -0.785..+0.33 (0.998 m long, muzzle forward at -Z, butt at +0.33 behind the hip).
- Clips: 17, exact names (Idle, Walk, SkatePush, SkateCruise, Ollie, Brake, Fall, BikePedal, Sit, CarDrive, SkateGlide, SkateOllie, Bail, IdleLook, EmoteWave, Point, Victory); 20 channels each (19 rotation + 1 translation), LINEAR; durations Idle 3.000 s, Walk 0.800 s, Point 1.467 s (44 f at 30 fps), IdleLook 1.800, Victory 1.400, Bail/Fall/EmoteWave 1.333, BikePedal/CarDrive 1.200, Sit/SkatePush 1.000, Brake/SkateCruise/SkateGlide/SkateOllie/Ollie 0.800. Loop-clean on the 16 loops (first vs last key: rotation <= 0.036 deg, translation 0.000 m); Point has no jump. Keys are sparse on a 30 fps time base: 5-9 keys per channel (Point keys at frames 0/4/8/14/16/22/30/44).
- Atlas: 1024x1024 RGB, 159 colours, bg (86,70,56), non-bg 1,039,222 px; 34 tiles in 736 px height (UV v max 0.717); palette tiles match the spec table (tan field jacket, olive pockets/cuffs/knee patches/mitts/pack, charcoal torso/hood/neck, slate trousers, cream mask with rust stripe, wood rifle stock/fore-end, dark receiver/scope/mag, steel barrel). **97 px with luma < 20 (min 8.0)** - the muzzle bore tile (confirms critic P1-3).

### UV audit (paint meshes: triangle UV area < 1e-10; parts attributed by tri block = spec part table order, block sums equal)
| Mesh | Parts | Tris | Zero-area UV | Min UV area | UV bbox (u, v) |
|---|---|---|---|---|---|
| RaiderNightC_Body | 18 | 2,680 | **0** | 2.84e-6 | u 0.007..0.966, v 0.004..0.717 |
| RaiderNightC_Gear_Hood | 5 | 272 | **0** | 1.22e-5 | u 0.001..0.839, v 0.004..0.717 |
| RaiderNightC_Gear_Pack | 3 | 224 | **0** | 1.63e-5 | u 0.351..0.577, v 0.253..0.639 |
| RaiderNightC_Gear_Rifle | 8 | 388 | **0** | 8.25e-6 | u 0.002..0.952, v 0.549..0.717 |
| RaiderNightC_ink | 1 hull shell | 3,564 | 3,564 (flat HullPart, by design) | 0 | flat |

- Paint: **0 zero-area UV tris on all 34 parts** (clean). UVs inside [0,1]. Ink flat UV by design (no atlas tile).

### Browser check (390x844, cloud preview, local server of the merged branch, `?verify=rc7`)
- 0 page errors for the whole load and capture session (`window.__verr` []). Viewport pinned 390x844 for every canvas capture; the page shot is the browser tab at 1024x693 (HUD "DAY 7 | 12:07 | Noon", health/stamina 100).
- Model pack: `modelSources.raider.nightC = 'new:raider-night-c'`; fetch `models/raider-night-c/raider-night-c.glb` HTTP 200, 685,816 B; `modelPack.report()` manifest loaded, listed 75 models including `raider-night-c`. Baseline wiring `nightC: 'raider-night-c'` already exists in `web/model_pack.js` line 62 and `game.js` actor keys `['night','nightB','nightC']`, so raid actor 2 loads the new GLB.
- Template (`modelPack.load('raider-night-c')`): Scene > RaiderNightC_Root > RaiderNightC_Armature > 5 SkinnedMesh (Body 2,680, Gear_Hood 272, Gear_Pack 224, Gear_Rifle 388, ink 3,564 tris) + 19 bones. 17 AnimationClips load in game, names and durations as above, 20 tracks each. Base `c340af0` (`attachClips`, `web/model_pack.js` lines 171-178) now attaches the clips as `scene.animations` on loaded/peeked templates, so the raid actor template carries them.
- Raid actor: `__rsw.forceRaidNight = true`, `setSurvivalDay(7)`, `setVeh('walk')`, cycle pinned 103.2 -> raid active, wave 3; actor 0 (2219.3, -2435.3) holds raider-night, actor 1 (2191.9, -2471.7) raider-night-b, actor 2 (2176.6, -2429.8) `night-raider-2` holds the raider-night-c GLB. Clone tree: `Group night-raider-2 > Group '' (holder, rotation.y 3.142) > Group Scene > RaiderNightC_Root > RaiderNightC_Armature > 5 SkinnedMesh + 19 bones` (own skeleton via `cloneSkinnedScene(tpl)` at `web/night_raid.js` line 225).
- **RESOLVED upstream - facing (base `c340af0`, PR #117).** `makeActorMesh()` (`web/night_raid.js` lines 232-236) wraps each GLB clone in a holder with `rotation.y = Math.PI` because the raider GLBs face -Z; `face()` keeps its +Z convention. Live check: at photo spot 1, native face() yaw toward the camera = **-0.995 rad** (no +pi), forward dot toward the camera **1.000**; while the game drove actor 2 walking, its game yaw 0.957 gave front toward the base centre dot 0.972. All shots (noon, night, close-up, side, back, scale, as-shipped enlarged) show the mask/front at the game's native yaw; no `face() + pi` used anywhere in this report.
- **RESOLVED upstream - clips bound (base `c340af0`, PR #117).** `makeActorMesh()` creates `new THREE.AnimationMixer(inst)` and one clipAction for each of the 17 clips (`web/night_raid.js` lines 237-245); `playActorClip` / `tickActorClip` play Idle 3 s while standing/waiting, Walk 0.8 s while moving (timeScale = speed / 1.1 m/s), Point 1.467 s one-shot (`LoopOnce`, `clampWhenFinished`) on each barrier hit then back to Idle; `disposeActor` stops the mixer. Live check on actor 2 (`nightRaid.listActors()`): anim **Walk** t 0.57 -> 0.79 while it walked to the base, then **Idle** t 0.22 -> 1.2 -> 2.2 at the base; the game's own mixer moved the bones (Walk boot vertex 57.4 mm below ground, see Pixel/Issues). So "17 actions bound" = 17 clips present, loaded and bound; the game plays Idle and Walk live. Point is wired to barrier hits; this base profile has no barriers (`base.listPieces()` = [], plan line "No intact closed barrier: raiders can walk straight in"), so the raid ran phase `idle` ("prowling") and no live Point fired. The Point frames in the pose sheet use a temporary runtime `AnimationMixer` on the actor clone (same clips), and the numbers below are model measurements on the clip data.
- Side observation (not PR #95): in this run actor 1 (raider-night-b) reported `anim ""`, `animTime null` in `listActors()` while actors 0 and 2 played Walk/Idle; not investigated here.
- Notes on the run: the cloud proxy had cached the old `web/night_raid.js`; the page was loaded with a cache-busting fetch for `web/night_raid.js` and `web/model_pack.js` only (server files unchanged; verified the served module had `holder.rotation.y = Math.PI` and `new THREE.AnimationMixer`). A long capture session reached the survival game-over screen (health 0); the run was restarted with the game's "Run day 7 again" button, health/stamina/hunger/thirst held, and all shots and numbers are from that play session. Actor 2 was frozen at runtime (`nightRaid.update` no-op; actors 0 and 1 hidden; player root and player shadow hidden for the close-up/side/back/pose shots). Noon pins `survival.cycle` 30.55 (timeOfDay "Noon", progress 0.255); night pins 103.2 (`survival.night.getProgress()` = **0.862**, timeOfDay "Dusk"). Photo spot 1 (1109.9, -899.2), on foot.
- As shipped draw: raider group visible vs hidden changes `renderer.info.render` by **+5 calls, +7,128 tris** (exact model tris 2,680 + 272 + 224 + 388 + 3,564) at the settled noon gameplay camera; the visible/hidden frames differ by 5,116 px around the actor incl. its ground shadow (bbox 228..324 x 257..401); the actor is visible in the as-shipped frame with the mask/front toward the camera (`raider-night-c-verify-as-shipped-390x844.png` panels 2-3).
- Feet on the ground: model min y 0.000 (paint and ink); game sets `group.position.y = groundHeight(a.x, a.y) + (a.zBob || 0)` with zBob 0 when standing/attacking. Posed at noon: group y 1.4439 = `groundAt(1114.1, -897.3)` 1.4439 -> **0.000 m gap**; close-up 1.465 = 1.465; scale 1.472 = 1.472; night 1.479 = 1.479. With the clips bound, the boots dip below the ground plane in Idle (-5.5 mm worst; live -5.1 mm), Walk (-48.4 mm paint, -56.0 mm ink worst; live worst vertex -57.4 mm) and Point (-23.2 mm at f14); at 390 px the Walk dip is not visible.
- Scale: raider 1.86 m to hood top (ink top 1.872), 0.74 m wide paint (0.77 incl. ink), 1.115 m deep with the rifle. At 3.03 m from the camera in the scale shot it is **162x384 px** (Idle clip); the player is 361 px tall at 3.15 m -> distance-corrected raider 369 px = 1.02x the player (raider-night-b was 1.03x).
- Shots: noon gameplay raider at player + (4.2, 1.9) m facing the camera at native face() yaw (-0.995 rad), camera yaw -0.34, pitch 0.01, zoom 1 (8.18 m from camera); night 0.86 player heading -1.995, raider 1.1 m ahead + 0.55 m right of the player, facing the camera, camera yaw -0.28, pitch 0.02, zoom 1 (4.66 m from camera); close-up raider 0.30 m ahead of the player with the player root and player shadow hidden, camera yaw 0, pitch 0.10, zoom 0.65 (2.62 m); side profile same close-up camera with the actor turned +90 deg and shifted 0.35 m left so the whole rifle fits; back view same close-up camera with the actor turned 180 deg; scale raider 0.80 m right + 0.05 m ahead, camera yaw -0.34, pitch 0.03, zoom 0.86 (3.03 m from actor); pose sheet noon close-up camera, player hidden, temporary mixer.

### Pixel numbers (ID mask: paint green, ink magenta, rest black; 390x844 canvas; actor in the game's Idle clip)
| Shot | Raider bbox px | Paint px | Ink px (share) | Ink on silhouette edge | Paint med sRGB / L / sd | L p10-p90 | bg ring med L | dL paint vs bg |
|---|---|---|---|---|---|---|---|---|
| Noon gameplay (4.6 m from player, 8.2 m from camera) | 59x144 | 3,729 | 714 (16.1%) | 49.6% | [56,44,29] / 45.2 / 37.2 | 18.4-111.1 | 134.8 | -89.6 |
| Scale (3.0 m from camera, with player) | 162x384 | 28,047 | 5,587 (16.6%) | 59.5% | [59,45,29] / 47.1 / 40.5 | 15.0-115.9 | 82.3 | -35.2 |
| Close-up front (2.6 m from camera, player hidden) | 184x446 | 37,061 | 7,339 (16.5%) | 60.0% | [59,45,29] / 47.1 / 41.5 | 15.5-117.8 | 89.8 | -42.7 |
| Side profile (close-up camera, actor +90 deg) | 275x444 | 29,252 | 6,976 (19.3%) | 59.7% | [80,56,32] / 60.4 / 36.6 | 19.2-116.1 | 83.9 | -23.5 |
| Back 3/4 (close-up camera, actor turned 180 deg, in shade) | 186x441 | 38,471 | 7,328 (16.0%) | 64.0% | [33,15,4] / 17.8 / 18.2 | 4.6-44.6 | 90.7 | -72.9 |
| Night 0.86 (4.7 m from camera, front-lit from the east) | 103x250 | 11,402 | 2,141 (15.8%) | 53.3% | [13,6,5] / 7.2 / 14.8 | 0.4-33.5 | 12.6 (frame 11.0) | -5.4 |

- Noon: bright paint (L > 110) 10.3% (close-up 11.9%, scale 11.4%, side 11.7%), q98 146.0-163.8, max L 202.7-208.4 (mask cream, tan sleeves, knee patches); dark share (L < 30) 19.9-32.0%. Ink med L 1.8-8.5, 15.8-19.3% of raider px, 49.6-64.0% of the silhouette edge (outer silhouette ink pixels are thinner in the Idle clip than in the rest pose at 390 px); clean contour shell, ink does not bleed over paint faces. Ink share is 2-3 points above raider-night-b (15.3-16.3%) - the rifle adds hull edges; the side view has the highest ink share (19.3%) because the rifle is seen full length.
- Night 0.86: paint med sRGB **[13,6,5]**, L 7.2; q75 16.7, q90 33.5, q98 **51.7**, **max 96.4** (mask); 86.6% of raider px below L 30 (0.0% above L 110); ink med L 0.2; bg ring 12.6 -> paint is 5.4 below bg, ink 12.4 below bg. **Reads, silhouette-level**: the cream mask is the brightest patch and the tan sleeves catch a little light; the dark silhouette separates from the dusk field/sky. Comparable to raider-night-b (paint med [9,5,4] L 5.3).
- Read at 390 px: YES at 4.6 m (59x144 px) - hooded figure with a pale mask and tan sleeves; the rifle is foreshortened from the front and reads as a dark blob at the right hip; from the side (275x444 px) the scoped bolt-action rifle reads clearly.

### Art judgement (viewed: contact sheet, close-up, side, back, crops 2.4x/1.75x/1.7x/1.2x/1.6x, pose sheet, page shot)
- **Hood**: PASS - dark rounded hood crown with hatch and a collar band at the neck; top at 1.86 m.
- **Mask**: PASS - cream rectangular mask with a rust horizontal stripe and rows of stitch dots, dark ink outline, side straps; pale face patch is the brightest part and reads mask-like at 390 px.
- **Jacket**: PASS - tan field jacket (tan sleeves and rim) with a dark brown hatched front panel, two square pocket flaps, olive cuffs; hem band. Reads as the field-jacket variant, clearly different from raider-night-b's charcoal jacket.
- **Trousers/boots**: PASS - slate trousers with olive knee patches, dark laced boots.
- **Pack**: PASS - small olive pack with pocket/flap on the back, straps; no bedroll (correct for C).
- **Rifle**: PASS as a model, ISSUE as a pose (see Issues 3-4): wooden butt stock, dark receiver with scope on top, wooden fore-end, steel barrel, muzzle; 0.998 m long. From the side it reads clearly as a scoped bolt-action rifle; from the front it is foreshortened to a small dark blob at the right hip.
- **Silhouette/read**: PASS - reads as Raider C from the spec at 390 px; distinct from A (no flashlight, rifle) and B (tan jacket, small pack, no bedroll).

### Issues and notes
1. **RESOLVED upstream (base `c340af0`, PR #117): facing.** Holder `rotation.y = Math.PI` in `makeActorMesh()`; native face() yaw now shows the front (dot 1.000 toward the camera; live walk dot 0.972 toward the base centre); no `face() + pi` used in any shot.
2. **RESOLVED upstream (base `c340af0`, PR #117): clips bound.** 17 clips bound to a per-actor `AnimationMixer`; live actor 2 played Walk then Idle with animTime advancing; Point wired at barrier hits. Live Point not seen in this run because this base profile has no barriers (raid phase `idle`, prowling).
3. **ISSUE (model, confirms critic P1-1): the rifle sits in neither hand.** Nearest-vertex distances (mm, in-page three.js skinning): right mitt -> stock wrist **41.3** (hand.R bone -> stock wrist 126.6), left mitt -> fore-end **469.5** (hand.L -> fore-end 529.3). The distances are identical in rest, Idle and Point (arms move <= 8.0 deg in Point: lower_arm.R 8.0, chest 7.6, spine 6.4, lower_arm.L 6.0, head 5.0, upper_arm.R 4.5, upper_arm.L 2.2) - the rifle never reaches either hand. The rifle is tucked at the right hip under the right arm (x 0.082..0.2825), pressed into the jacket side; the right sleeve hangs in front of it. The builder's "arms <= ~3 deg" note is false (8.0 deg).
4. **ISSUE (model, confirms critic P1-2): rifle orientation and seams.** Rest/Idle: muzzle (0.098, 1.088, -0.773), butt (0.259, 0.952, 0.194) -> muzzle **136 mm above** the butt, direction (-0.088, 0.038, -0.995) = nearly level, pointing slightly up (rest 166 mm above, 8-10 deg up), not "muzzle down-forward". Point aim (f8-f22): muzzle (0.064 left, 0.988, -0.79) -> **99 mm lower and 162 mm left** of Idle, direction (-0.30, -0.27, -0.91) = down 15.7 deg, left 18.3 deg; butt stays at the hip. Recoil f14 -> f16: muzzle rises **140 mm**, hips move **30 mm back** (z -0.018 -> +0.012), butt back 14 mm; settle f22 returns to aim; f44 = Idle f0. Seam gaps (vertex min, mm): fore-end/barrel 34.5 rest -> **47.3** in Point f8-f22 (+12.8); wrist/receiver 11.8 -> 4.8 (-7.0); butt/wrist 17.7 -> 15.2; receiver/fore 7.9; barrel/muzzle 12.4; scope 7.6 -> 7.1; mag 15.1. The critic's 19.7 mm surface tear is larger than the 12.8 mm vertex gap change; both show the fore-end/barrel seam opens in Point.
5. **ISSUE (model, confirms critic P1-2): feet below ground in clips.** Boot min y (mm, paint / ink): Idle worst **-5.5** (f40-f50, 0 at f0/f90); Walk worst **-48.4 / -56.0** (f2/f14; every frame below 0, best -5.4 at f6/f18); Point worst **-23.2 / -23.8** (f14; -21.2 at f8, -19.0 at f15, -14.8 at f16, -8.8 at f30, 0 at f44). Now that the clips are bound, this shows in game: live sampling with the game's own mixer gave worst vertex **-57.4 mm** in Walk and **-5.1 mm** in Idle. At 390 px the Walk dip is not visible.
6. **ISSUE (model, confirms critic P1-3): atlas near-black pixels.** 97 px with luma < 20, min 8.0 (muzzle bore tile). Small; the bore reads as a dark hole at the muzzle.
7. **Note (5-draw gear waiver).** 5 draws / 2 materials: `RaiderNightC_Body` (18 parts), `RaiderNightC_Gear_Hood` (5: hood + mask + straps), `RaiderNightC_Gear_Pack` (3: pack + straps), `RaiderNightC_Gear_Rifle` (8 parts), `RaiderNightC_ink` (34 hull parts). The 5 gear pieces are merged into 3 gear meshes (mask into Gear_Hood, straps into Gear_Pack); same 5 draws as raider-night / raider-night-b. The spec/README waiver covers 5 draws / 2 materials; the gear-node note in README/AUDIT is outside the PR files.
8. **Note (material vs spec text).** Paint `specularFactor` 0.2 (spec text 0.10; equal to raider-night / raider-night-b); ink `specularFactor` 0, roughness default 1.0 (spec 0.10 / 0.95) - README declares the ink values as the style/verifier rule; ink has no COLOR_0, paint COLOR_0 has the 3 value bands.
9. **Note (atlas/UV).** UV v max 0.717 (row 734), 34 tiles in 736 px height; ink flat UV by design; 159 colours.
10. **Note (clips).** Sparse LINEAR keys on a 30 fps base - 5-9 keys per channel (Idle 7 keys / 3.0 s, Walk 9 / 0.8 s, Point 8 keys / 1.467 s); loop-clean on the 16 loops; aliases present by name; the live mixer plays linear, segmented motion.
11. **Note (docs stale text).** The spec header and README paragraph say "not in `web/model_pack.js` yet", but base already has `nightC: 'raider-night-c'` (`web/model_pack.js` line 62) and the game loads it (modelSources `raider.nightC` = new:raider-night-c). Doc-only.
12. **Note (model).** Box shoulders, arms hang straight; the rifle is 0.998 m long (+4% vs spec 0.96 m) and makes the model 1.115 m deep; from the front the rifle is mostly hidden behind the right arm and torso.
13. **Note (other actors).** Actor 0 uses the raider-night GLB (played Walk/Idle); actor 1 uses raider-night-b (reported anim "" / animTime null in this run - side observation, not investigated); actor 2 uses raider-night-c (Walk then Idle live).

### Verdict
**ISSUES**. The model passes the file/structure checks: files/SHA/manifest, spec check, node tests, 5 draws / 7,128 tris / 2 materials / 1 atlas (34 tiles), 19 bones, 17 clips, 0 zero-area paint UV tris on 34 parts, paint lands on the body, hood + cream mask with rust stripe + tan field jacket with olive pockets/knee patches + small pack + scoped bolt-action rifle read at 390 px, feet at ground 0.000 m at rest, scale 1.86 m, night median sRGB [13,6,5] L 7.2. The two game-level issues from the first pass are fixed upstream on base `c340af0` (PR #117) and re-checked live: the raider faces its target at native yaw and the clips are bound (live Walk -> Idle); as shipped the actor draws +5 draws / +7,128 tris with no rebind. The batch is still **ISSUES** because the critic's shape note is confirmed by measurement on the model: the rifle sits in neither hand (right mitt 41.3 mm from the stock wrist, left mitt 469.5 mm from the fore-end, constant in Idle and Point), it is tucked at the right hip and horizontal (muzzle 136 mm above the butt in Idle), Point aim lowers the muzzle 99 mm and moves it 162 mm left (down 15.7 deg, left 18.3 deg), the fore-end/barrel seam opens +12.8 mm in Point, the boots go below ground in Walk (-48.4 mm paint, -56.0 mm ink, every frame; live worst vertex -57.4 mm), Point (-23.2 mm) and Idle (-5.5 mm; live -5.1 mm), and 97 atlas px have luma < 20 (min 8.0). All shots are on base `c340af0 + PR #95`, as shipped, with the game's native facing; the actor is in the Idle clip in the stills, and the Point frames in the pose sheet use a temporary runtime `AnimationMixer` on the actor clone (live Point not seen: no barriers on this base profile).

Shots (`models/screenshots/`): `raider-night-c-verify-noon-390x844.png` (noon gameplay, native face), `raider-night-c-verify-night-390x844.png` (night 0.86), `raider-night-c-verify-closeup-390x844.png` (front close-up, player hidden), `raider-night-c-verify-side-390x844.png` (side profile: rifle at right hip), `raider-night-c-verify-back-390x844.png` (back 3/4 close-up: small pack), `raider-night-c-verify-scale-player-390x844.png` (player + raider), `raider-night-c-verify-contact-390x844.png` (2x3 sheet), `raider-night-c-verify-paint-crops.png` (atlas + palette + crops), `raider-night-c-verify-as-shipped-390x844.png` (same camera: hidden / as shipped visible / 2.5x enlarged front), `raider-night-c-verify-idle-point-390x844.png` (Idle/Walk/Point aim/recoil/settle, front + side, with the rifle/hand/seam/ground numbers), `raider-night-c-verify-page.png` (browser tab shot with HUD, Day 7 12:07 Noon).

### NOT VERIFIED
- Live Point (aim/fire) on the raid actor: this base profile has no barriers, so the raid ran phase `idle` (prowling) and no barrier hit fired; Point was applied only with a temporary runtime `AnimationMixer` on the actor clone. Idle and Walk were seen live with the game's own mixer.
- The other 14 clips beyond Idle, Walk and Point (only names, durations, loop-clean and key counts checked).
- Real raid combat behaviour (barrier hits, damage, breach, kill) and actor 1's empty anim field (side observation).
- Mobile touch controls and other viewport sizes (390x844 only).
- The other 8 props in the queue (not started).
