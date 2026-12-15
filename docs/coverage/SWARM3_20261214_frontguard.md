# SWARM3 frontguard — frontage-tree guard evaluation design (2026-12-14)

Scope: junction `rogersville-world` only. **Spec only: no code edits, no
browser run, diffs below NOT applied.** Anchored at HEAD `93fc92e`
(verified at pass start); HEAD drifted mid-pass to `726782d` (boss
batch2a) — `town.json`/`roads.json` identical across the drift, both
substring sites re-grepped intact (`web/game.js:2754,3775`), line refs
below are the re-grepped current ones; re-grep by symbol when patching.
Extends `SWARM3_20261214_lampbug.md` (the `isUS72` fix spec) and inputs
from the sightlines lane (`SWARM3_20261214_sightlines.md` §guard audit)
and props lane (`SWARM3_20261214_props.md`, trees row). Offline station
counts replayed read-only this pass from committed `town.json` (510
roads); guard pass/fail needs the browser evaluation designed in §3.

## Verdict

**The 75→0 frontage delta is exact at station level and unmeasured at
placed-tree level — and only a pre-fix browser census can measure it.**
The frontage loop (`game.js:3773-3794`, current lines) gates on the bare
substring `(r.name||'').indexOf('72')` at `:3775`, second site of the
lampbug pair, and generates fully deterministic candidates (22 m start,
34 m steps, alternating side by station parity, fixed 12 m offset
`17/2+3.5` at `:3789`). Pre-guard stations replay to **421 on United
States Highway 72, 75 on Lauderdale County 572, 0 everywhere else**
(§2). After the `isUS72` fix (lampbug §3): **421 → 421, 75 → 0**. But
placement then passes one guard — `clearOfBuildings(bGrid,tx,ty,9)`
(`:3791`) — whose index `bGrid` is built from the *merged* footprint
set (kept OSM + Blender rects, `:3419-3438`), which depends on a
4 s rects race at load (`:7015-7020`). Placed Co. 572 trees today are
some unknown P with 0 ≤ P ≤ 75; the placed delta is −P, measurable only
in-browser, and the baseline is **destroyed by the fix** — so §3's
census must run *before* F1 lands. Two lanes must not be conflated:
guard-pass is **legality** (building clearance); it says nothing about
**visibility** — no junction/sightline term exists anywhere in the web
placement loops (sightlines lane: web row "No. Own-road offset only").

## Glossary (6)

| Term | Meaning here |
|---|---|
| Station | A deterministic candidate point from the loop arithmetic (frontage: `along=22; <total; +=34`, `:3781`), before any guard. |
| Exposure | Pre-guard station count per road name (Co. 572 = 75). An upper bound on placed trees, not a placed count. |
| Legal (guard-pass) | `clearOfBuildings(bGrid,x,y,r)` true (`:2663-2668`): no building **bbox** within r m (9 frontage / 11 generic). Bbox distance, not polygon distance; and grid lookup is by bbox *centre* cell (§4 R2). |
| Placed | Legal and actually emitted (`oakTree`, `:3792`). In GLB mode the whole procedural `trees` mesh is hidden with `townMeshes` (`:7025`), so placed ≠ visible there. |
| bGrid | The guard index: `Grid(28)` (`:3419`) over merged-set BBs (`:3434-3438`), mirroring `mergeBlenderCollision` (`:2255`). OSM-only if rects lose the load race (`rects=null` timeout path, `:7015-7020`). |
| Visibility fail | A placed tree that is legal yet occludes a junction sight triangle / camera view. No web guard tests this (sightlines lane R2); census §3 records it as a separate, currently-empty column — never inferred from guard-pass. |

## 1. Guard audit (web/game.js, current lines)

| Site | Rule | Fires for |
|---|---|---|
| `ROAD_W` `:236-239` | width by highway class (truck 12, primary 11, secondary 9, tertiary 7.5, residential 6.5, service 4…) | baseline everywhere |
| `roadWidth()` `:2752-2756`, substring test `:2754` | name contains `'72'` → 17 | **Bug B1.** Co. 572 (residential) gets 17 today; `isUS72` → 6.5 after fix |
| `clearOfBuildings` `:2663-2668` + `bboxDist` `:2656-2660` | reject if any indexed bbox within r m; `Grid.forNear` `:2643-2653` scans only cells overlapping the r-box, items inserted by bbox-centre cell (`:3438`) | the only placement guard in either tree loop |
| `bGrid` build `:3419-3438` | gridBBs = town BBs filtered (`!inTerrain \|\| overlaps rectBBs+3`, `:3434`) + all rectBBs (`:3436`); skipped entirely if `rects` null (`:3421` branch) | guard set = merged set, **not** `town.json` buildings alone |
| Generic loop `:3712-3748` (`plant=\|width<12` `:3721`, `lit=width>=9` `:3722`) | stations 14 m + 30 m (`:3723`), ≥40 m roads only; if `plant`: 34 % `rnd()` skip (`:3734`), offset `width/2+4.2+rnd()*6` (`:3735`), guard **11** m (`:3737`); else-if `lit`: lamp, **no guard** (`:3745`) | plant/lamp are mutually exclusive per station — `lit` lamps effectively need width ≥12 |
| Frontage loop `:3773-3794` | substring gate (`:3775`), stations 22 m + 34 m (`:3781`), side by parity (`:3788`), **hard-coded** offset 12 m (`:3789`, ignores actual `roadWidth`), guard **9** m (`:3791`), `oakTree` scale `1.5+rnd()*0.7` on place (`:3792`) | US-72 row today; phantom Co. 572 row today |
| `rnd()` `:2627-2631` | seeded LCG, `seedState=1` at load | generic loop draws rolls per station; frontage loop draws **only on placement** (scale) — candidate geometry is rnd-free |
| Load/rects `:7015-7025` | `Promise.race(blenderRectsP, 4000 ms)`; `townMeshes` captured after `buildWorld` | rects present/absent changes bGrid; GLB mode hides procedural trees |

**Per road class, which guards fire** (effective width after B1):

| Class (examples in town.json) | Width | Generic branch | Guards on candidates | Frontage row |
|---|---|---|---|---|
| US-72 exact (trunk, `United States Highway 72`) | 17 | lamp (plant false) | lamp: none; frontage: 9 m bbox | ✔ fires |
| Co. 572 **before** fix (residential, substring hit) | 17 phantom | lamp | lamp: none; frontage: 9 m bbox | ✔ phantom fires |
| Co. 572 **after** fix (residential) | 6.5 | plant | 34 % rnd skip, then 11 m bbox | ✘ off |
| motorway 14 / trunk 12 (non-72 names) | 14/12 | lamp | none | ✘ |
| primary 11 / secondary 9 | 11/9 | plant (else-if kills lamp) | 11 m bbox after rnd skip | ✘ |
| tertiary 7.5 … footway 2, unknown→6 | ≤7.5 | plant | 11 m bbox after rnd skip | ✘ |

No other guard exists in either loop: no cross-road/junction distance,
no sight-triangle, no water/terrain check, no pairwise spacing beyond
station arithmetic, no canopy-radius term (sightlines lane, web rows).

## 2. Expected deltas after the isUS72 fix (replayed this pass)

Frontage stations (22 + 34k < record length, per record):

| Road name | Highway / records / length | Width old → new | Frontage stations old → new | Lamps (control) old → new |
|---|---|---|---|---|
| United States Highway 72 | trunk / 19 / 14 423 m | 17 → 17 | **421 → 421** | 479 → 479 |
| Lauderdale County 572 | residential / 2 / 2 543 m | 17 → **6.5** | **75 → 0** | 85 → 0 |
| All other 488 records | — | unchanged | 0 → 0 | 0 → 0 |

Names sweep: of 510 records only these two names contain substring
`72` (verified). Placed frontage trees = unknown subset of stations
after the 9 m guard: US-72 placed P₇₂ must be *identical* before/after
(deterministic candidates + unchanged bGrid geometry for US-72
stations — assert the per-station pass vector, §3); Co. 572 placed
P₅₇₂ (0 ≤ P₅₇₂ ≤ 75) → 0. Total frontage delta = −P₅₇₂, exact once
§3 measures baseline.

Co. 572 side-effects beyond the frontage row (lampbug §4 R2, extended):
width 6.5 flips Co. 572 into the generic `plant` branch — 85 generic
stations (14 + 30k), ~34 % rnd-skipped, offset 7.45–13.45 m, 11 m
guard — new roadside trees where lamps/phantom row were; `rGrid`
recorded width 17 → 6.5 (`:3439` loop) flips near-Co.572 buildings out
of the `onStrip` retail test (`near[2]>=9`, `:3554`) and street-facing
selection (`:3619`); spawn/downtown candidates gated width ≥9
(`findDowntown` `:2850`, `placePlayer` `:6736`) lose Co. 572.

## 3. Census design (per road name; browser guard evaluation)

**Run order is load-bearing: baseline before F1, rerun after, same
conditions.** Each run: fresh page load (reseeds `rnd`), procedural
mode required (GLB mode hides the mesh — record mode), and the run
record must log: `rects` present + count, bGrid size, HEAD, mode.
A run with rects timed out (OSM-only bGrid) is a different guard set
and is **not comparable** — discard, don't average.

Instrumentation (proposed, NOT applied — temporary probe in the two
loops, removed before shipping F1):

```js
// inside frontage loop (:3791), per record r:
const c = (window.__rsw.fc ??= {})[r.name] ??= { stations:0, pass:0, byRecord:{} };
const rec = c.byRecord[idx] ??= { stations:0, pass:0, fails:[] };
c.stations++; rec.stations++;
// distance-returning variant of clearOfBuildings for the log:
const d = clearDist(bGrid, tx, ty);           // min bboxDist within 9 m scan, or >9
if (d < 9) { rec.fails.push([+tx.toFixed(1), +ty.toFixed(1), +d.toFixed(2)]); continue; }
c.pass++; rec.pass++;
```

Output rows keyed by `(name, highway, recordIndex)` with columns:
`stations, pass, fail, minFailDist, failCoords[]`. Per-name rollup is
the regression artefact; per-record matters because US-72 is 19
records — guard failures cluster downtown (dense frontage) vs rural
tails, and a name-only total would hide a one-record shift.

**Assertions (proof bar §6):** US-72 stations 421→421 and per-station
pass vector identical; Co. 572 stations 75→0 (name gate fires before
any guard — exact, guard-independent); all other names 0→0. Generic
loop is censused separately as *station* counts only (candidates
depend on the rnd stream, §4 R3 — placed-count equality town-wide is
**not** assertable and must not be claimed).

Offline replay (this pass, python over `town.json`) covers stations
exactly — candidate geometry is rnd-free in the frontage loop. It
cannot cover pass/fail: that needs bGrid as built in-browser (merged
rects, terrain filter, centre-cell quirks).

## 4. Top risks

| # | Risk | Why / mitigation |
|---|---|---|
| R1 | **Rects race changes the guard set.** 4 s timeout (`:7015`): slow load → OSM-only bGrid → different pass counts with no code change. | Census logs rectsN + bGridN per run; compare only like-with-like; wait for rects before reading census. |
| R2 | **Guard is approximate: bbox + centre-cell.** `forNear` scans the 9 m box's cells, but BBs are inserted by centre (`:3438`) — a large footprint whose centre cell is >9 m away but whose edge is within 9 m is never tested (false pass); conversely bbox corners over-reject diagonal approaches (false fail). | Census fail-coords expose false fails; false passes are invisible to census — note as known guard limit (sightlines lane territory), do not "fix" inside F1. |
| R3 | **Rnd stream shift.** Co. 572 generic-branch flip inserts rnd draws (records at town.json idx 58, 394 in road order); frontage scale draws (`:3792`) also shift for later US-72 records once Co. 572 placements vanish. Downstream generic trees change skip/offset/species legitimately. | Assert stations + frontage pass vector (§3), never mesh identity or generic placed counts. Visual-proof US-72 and one Co. 572 stretch instead. |
| R4 | **Width knock-ons.** `rGrid` width 17→6.5 flips building class tests (`:3554` retail-on-strip, `:3619` street face) and width≥9 spawn/downtown candidacy near Co. 572. | Proof logs anchor/spawn + counts class flips within 45 m of Co. 572 points; expected flips are reviewed, not silent. |
| R5 | **Legality ≠ visibility (lane conflation).** A legal frontage tree can still block a junction sight triangle; the frontage loop has no junction term (sightlines R1/R2, 408 junctions unguarded town-wide). Closing F1 does not close sightlines. | Census §3 has no visibility column by design; sightline work is a separate slice (§5 S4) with its own junction-distance guard proposal in the sightlines lane. |
| R6 | **Partial-fix trap.** Fixing only `:2754` (width) leaves the phantom row (offset hard-coded 12 m regardless of width, `:3789`); fixing only `:3775` leaves 85 lamps + 17 m ribbon. | Proof greps both sites (§6); `isUS72` shared predicate, lampbug §3 snippet. |

## 5. Slice order

| Slice | Work | Exit evidence |
|---|---|---|
| **S0 baseline census (pre-fix, browser)** | §3 probe on current HEAD, procedural mode, rects confirmed loaded. Capture P₅₇₂, P₇₂ pass vector, anchor/spawn log. | Per-name/per-record table attached; P₅₇₂ recorded (0 ≤ P ≤ 75). **Must precede S1.** |
| **S1 isUS72 fix** | lampbug §3: shared predicate, replace `:2754` and `:3775`. Probe removed. | Grep: zero bare-`'72'` name tests in `web/game.js`. |
| **S2 rerun census** | Same conditions as S0. | §6 assertions. |
| **S3 visual proof** | Co. 572 stretch (6.5 m ribbon, no lamp row, no frontage row, generic trees reviewed), US-72 downtown stretch, spawn shot. | Shots filed; generic-tree appearance on Co. 572 accepted explicitly (R3/R4). |
| **S4 (separate lane, not F1)** | Junction/sight-distance column + guard term per sightlines lane proposal. | Its own spec/proof; F1 must not wait for it. |

## 6. Proof bar (all required before "done")

1. **Stations (exact):** per-name frontage census 421→421 (US-72),
   75→0 (Co. 572), 0→0 all other names; total 496→421. Lamp control
   479→479 / 85→0 / 564→479.
2. **Guard (browser, S0 vs S2, same mode + rects state logged):**
   US-72 per-station pass vector identical, P₇₂ unchanged; Co. 572
   placed = 0; P₅₇₂ baseline reported in the landing note.
3. **Grep:** `indexOf('72')` = 0 hits in `web/game.js` (vendored
   `three.module.js` excluded).
4. **Side-effects logged:** anchor road + spawn coords and near-Co.572
   building-class flips before/after (R4); identical or explained.
5. **Visual:** Co. 572 stretch + US-72 spine shots (S3); zero console
   errors; `python -m pytest tests -q` passes.

## 7. Blender parity note

Blender never had the bug and needs no change for F1: width test is
full-phrase `"united states highway 72" in lname`
(`scripts/build_world_data.py:113` → 17 tier1 / 12 tier2 measured;
Co. 572 falls to `geo.road_width_for_highway` residential ≈6.2 m), and
every `blender_scene.py` 72-match is the same full phrase (`:6680,
7245, 9982, 10603, 10627` …). The downtown frontage *tree* stage
(`blender_scene.py:10596-10637`) is concept-parity, not geometry
parity: named-street loop incl. full-phrase US-72 clipped to
x 1800–2600 (`:10627-10628`), offset 8.5 m centreline, 18 m steps,
guard = building-**centre** >12 m (`:10592-10593`) + pano keep-outs
(`:10678-10681`) — vs web 12 m / 34 m / bbox-9. Parity bar after F1:
**zero Co. 572 frontage-row trees in both builders; US-72 row present
in both** (counts legitimately differ). Co. 572 generic scatter trees
exist in Blender Tier2 under the ≥8 m edge guard — web generic-plant
trees are the analogue, counts not expected to match. GLB mode hid the
web phantom row anyway (`townMeshes`, `:7025`); no rebuild wanted.

> Skipped: browser run, all code edits (brief: cloud/light design
> lane; diffs NOT applied). Verified this pass: HEAD drift
> 93fc92e→726782d with `town.json` byte-identical and both substring
> sites intact; station counts 421/75/0 and lamp control 479/85/0
> replayed from committed data. Risk the implementer must know:
> **S0 baseline census is perishable** — once F1 lands, P₅₇₂ (how many
> phantom trees actually stood on Co. 572) is unrecoverable except by
> reverting the fix.
