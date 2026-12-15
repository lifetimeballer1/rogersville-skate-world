# SWARM3 guardcensus — GUARD CENSUS HARNESS (S0) implementation spec (2026-12-14)

Scope: junction `rogersville-world` only. **Spec only: no code edits, no
browser run.** HEAD verified `726782d` (git, junction) at pass start.
Parent design: `SWARM3_20261214_frontguard.md` (stations 421/75 replayed,
9 m guard, perishable P₅₇₂ ≤ 75 baseline). This doc turns its §3 sketch
into an executable S0 harness spec for the boss heavy lane: probe
additions, wait-for-rects protocol, output schema, determinism argument,
repeatability ×2. Offline checks this pass (read-only, committed data):
510 roads, 2557 OSM buildings, 2439 Blender rects; predicted merged
`bGridN = 3665` (see §3.2) vs 2557 OSM-only — the run-validity discriminator.

## Verdict

**S0 is implementable as a ~30-line in-`buildWorld` probe plus a polling
driver; no post-hoc replay is possible, and no seed plumbing is needed.**
Three facts force the design: (1) `bGrid` is a `buildWorld` local
(`web/game.js:3419`) never retained — the census must capture pass/fail
*during* the frontage loop, because the only post-hoc footprint list
(`town.buildingBB`, exposed via `__rsw.town:2437`) is mutated afterwards
by `mergeBlenderCollision:2325-2330` into a *different* set (ghost drops
`:2308-2315` that `bGrid`'s simpler filter `:3434` never applies).
(2) The rects race is unrecoverable in-page: if the 4 s timeout wins
(`:7015-7016`), `buildWorld` runs once with `rects=null` and the OSM-only
`bGrid` is frozen for that load — "wait longer" cannot fix a finished
run, only reload can. (3) Frontage candidates are rnd-free and the guard
is pure (§3.4), so a zero-draw probe is exactly repeatable across fresh
loads; repeatability ×2 is a hash-equality check, not a statistical one.
Recommendation: land the probe as a **permanent inert** `__rsw.guardCensus`
(precedent: `__rsw.collisionDropped:2324`, `__rsw.instancing:2391`) so the
post-fix S2 rerun reuses the identical instrument instead of a re-applied
patch; cost is one distance scan per frontage station (496 total).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Station | Deterministic frontage candidate (`along=22; +=34`, `:3781`) before any guard. |
| Guard-pass / legal | `clearOfBuildings(bGrid,x,y,9)` true (`:2663-2667`): no *scanned-cell* bbox within 9 m. Says nothing about visibility. |
| Placed | Guard-pass and emitted (`oakTree:3792`). In GLB mode the mesh is later hidden (`:2401`) — placed ≠ visible; census is mode-independent (captured inside `buildWorld`). |
| bGrid | Guard index `Grid(28)` (`:3419`) over merged-set BBs (`:3434-3438`); OSM-only (2557) if rects lose the race, merged (3665 predicted) if rects load. |
| Valid run | Census with `meta.rectsLoaded=true`, `rectsN=2439`, `bGridN` = offline-predicted merged count. Anything else is discarded, never averaged. |
| P₅₇₂ | Placed frontage trees on Lauderdale County 572 pre-fix; 0 ≤ P₅₇₂ ≤ 75. The perishable S0 number — unrecoverable after F1 except by revert. |

## 1. Guard-site audit (web/game.js, HEAD 726782d)

| Site | Rule | Notes for census |
|---|---|---|
| `Grid` `:2634-2654` | items inserted by **bbox-centre cell** (`add:3438`); `forNear:2643` scans only cells overlapping the r-box | A large BB whose centre cell is >9 m away but edge within 9 m is never tested → false pass, invisible to any census built on this scan. Known limit, do not fix in S0/F1. |
| `bboxDist:2656-2660` + `clearOfBuildings:2663-2667` | reject if any scanned bbox dist < r; comment says 11 m (`:2662`) but r is per-call-site | Census distance must replicate this exact scan (see `clearDist`, §3.1), not a global min. |
| `bGrid` build `:3419-3438` | `rects` present: kept OSM = `!inTerrain \|\| overlaps rectBB+3` (`:3434`) + all rectBBs. Absent: `town.buildingBB` as-is (`:3420`) | Simpler than `mergeBlenderCollision:2260` (no frontage-ghost/parcel drops `:2308-2315`) → guard set ≠ collision set. Census logs both counts (§3.2). |
| Starter extras `:3512` | `clearOfBuildings(bGrid,x,y,3.0)` | Third guard site (3 m). Out of frontage scope; listed so the audit is complete. Not censused in S0. |
| Generic loop `:3712-3748` | 34 % `rnd()` skip (`:3734`), offset `width/2+4.2+rnd()*6` (`:3735`), guard **11** m (`:3737`), species/scale draws (`:3738-3739`); lamps else-if (`:3743`) **unguarded** | Candidates are rnd-coupled → placed counts are not assertable pre/post fix (frontguard R3). S0 censuses frontage only; generic stations stay the offline replay. |
| Frontage loop `:3773-3794` | substring gate `'72'` (`:3775`), stations 22+34k (`:3781`), side parity (`:3788`), offset hard-coded 12 m (`:3789`), guard **9** m (`:3791`), scale draw on place (`:3792`) | **The S0 target.** Records at town.json idx 58, 394 (Co. 572) and 19 US-72 records; verified this pass. |
| `roadWidth:2752-2756` | substring `'72'` → 17 (`:2754`) | F1's other site. Census does not depend on it (offset is hard-coded), but `rGrid` width flips are a logged side-effect (frontguard R4). |
| Rects load `:6994-6996`, race `:7015-7016` | fetch `web/blender_buildings.json`, `.catch→null`; `Promise.race(…, 4000 ms → null)`; `buildWorld(data,rects):7020` | Fetch-error and timeout are indistinguishable downstream (both `null`) — probe must tag the source (§3.1d). Fetch requires http(s); `file://` always yields null. |

## 2. What S0 must produce

Per road name **and** per record: stations, pass, fail, fail coords with
min scanned distance, and the US-72 per-station pass vector — under a
logged rects state, twice, hash-identical. Expected station counts
(pre-fix): US-72 421, Co. 572 75, all other names 0; pass counts are the
measurement (P₇₂, P₅₇₂ ≤ 75).

## 3. Harness spec

### 3.1 Probe additions (proposed, NOT applied — heavy lane lands these)

All four touch points are inside `web/game.js`; constraints: **zero
`rnd()` draws, zero scene mutation, zero change to placement decisions**
(counter increments only; `clearOfBuildings` call replaced by an
equivalent distance test whose `< 9` must match it exactly).

**(a) Distance variant** — after `clearOfBuildings:2667`:

```js
// min bboxDist over exactly the cells clearOfBuildings scans; >r sentinel if none within r
function clearDist(index, x, y, r) {
  let d = Infinity;
  index.forNear(x, y, r, bb => { const v = bboxDist(bb, x, y); if (v < d) d = v; });
  return d;
}
```

`clearDist(bGrid,tx,ty,9) < 9` ⇔ `!clearOfBuildings(bGrid,tx,ty,9)` by
construction (same `forNear` box, same predicate) — the probe cannot
drift from the guard it measures. Do **not** widen the scan: a global-min
variant would silently "fix" the centre-cell false-pass and diverge
from placed reality.

**(b) Meta stash** — after the `bGrid` fill loop (`:3438`), capturing the
rects state at the only moment it exists:

```js
const fcMeta = { rectsLoaded: !!rects, rectsN: rects ? rects.length : 0,
  osmN: town.buildingBB.length, bGridN: gridBBs.length, cell: 28,
  seedBeforeFrontage: null, seedAfterFrontage: null };
```

**(c) Loop instrumentation** — frontage loop only. Needs the record
index, so `for (const r of data.roads)` (`:3774`) becomes indexed.
Per record `rec = {index, name, highway, stations:0, passFlags:"",
fails:[]}`; per station: `rec.stations++`; before the guard record
`seedBeforeFrontage = seedState` (once, at loop entry — `seedState` is
in scope, same file `:2627`); replace `:3791` with
`const d = clearDist(bGrid, tx, ty, 9); if (d < 9) { rec.fails.push({along, side, x:+tx.toFixed(1), y:+ty.toFixed(1), minDist:+d.toFixed(2)}); rec.passFlags += "0"; continue; } rec.passFlags += "1";`
and after the loop `seedAfterFrontage = seedState`. Roll up per name
(keyed by `r.name || ""`, highway recorded per record).

**(d) Freeze + expose** — at `buildWorld` end (`:3803`, before return):
`window.__rsw.guardCensus = { complete:true, meta:fcMeta, byName:{…} };`
Captured synchronously inside `buildWorld` — a lazy dump function would
read post-`mergeBlenderCollision`/post-traffic state and is forbidden.
Plus rects-source tagging at the race (`:7015`): tag whether `rectsData`
came from fetch, fetch-error, or timeout (e.g. wrap the race branches),
store as `meta.rectsSource ∈ {loaded, fetch-error, timeout}` — currently
all three named states collapse to `null` downstream.

Driver-visible surface after load: `__rsw.guardCensus` (frozen census),
`__rsw.town` (`:2437`, sanity only), `__rsw.blenderMap` (`:2358`, mode log).

### 3.2 Run protocol (wait-for-rects condition)

1. Serve repo root over http: `python -m http.server` (or existing dev
   server), URL `/index.html`. `file://` is invalid (fetch of
   `blender_buildings.json` fails → `.catch→null:6996` → guaranteed
   OSM-only run).
2. Fresh page load per run (reseeds `seedState=1:2627`, clears `__rsw`).
   Never reuse a page across runs.
3. Poll every 250 ms, ≤60 s: `window.__rsw?.guardCensus?.complete`.
4. **Validity gate (the wait-for-rects condition):** run is valid iff
   `meta.rectsLoaded && meta.rectsN === <rects in web/blender_buildings.json>`
   **and** `meta.bGridN === <offline-predicted merged count>`. The driver
   computes the prediction offline at run time by replicating
   `:3421-3438` in Python over committed `town.json` +
   `web/blender_buildings.json` (this pass: 2557 OSM, 2439 rects → kept
   1226 → **bGridN 3665**; OSM-only run reads 2557). Never hardcode 3665 —
   recompute per HEAD/data.
5. If `complete && !rectsLoaded`: the load already lost the 4 s race
   (`:7016`) — **discard, reload, log attempt #**; ≤3 retries, then stop
   and report (slow-disk/cold-server symptom, not data). Never average
   mixed-rects runs; never "wait" on a completed page.
6. On valid complete: dump `JSON.stringify(__rsw.guardCensus)` plus
   driver-side `{head, url, attempts, fetchedAt}` (fetchedAt/attempts
   live outside the hashed census payload).
7. Repeat step 2–6 immediately for run #2 (§3.4).

### 3.3 Output schema

```json
{ "complete": true,
  "meta": { "rectsLoaded": true, "rectsSource": "loaded", "rectsN": 2439,
            "osmN": 2557, "bGridN": 3665, "cell": 28,
            "seedBeforeFrontage": 0, "seedAfterFrontage": 0 },
  "byName": { "United States Highway 72": {
      "stations": 421, "pass": 0, "fail": 0,
      "records": [ { "index": 105, "highway": "trunk", "stations": 0,
                     "passFlags": "101…",
                     "fails": [ {"along":22,"side":-1,"x":0.0,"y":0.0,"minDist":0.0} ] } ] } } }
```

Per-name rollup = regression artefact; per-record rows matter because
US-72 spans 19 records (idx 105–478) and failures cluster downtown.
`passFlags` (station-ordered `0/1`) is the pre/post-fix identity vector
for US-72; `fails[].along/side` align stations after F1 shifts nothing
in US-72 order. Archive suggestion: `docs/coverage/guardcensus_baseline.json`
(run#1 payload + driver block) beside this spec.

### 3.4 Determinism (seeded rnd stream) and repeatability ×2

- `rnd()` is a fixed LCG, `seedState=1` at module load (`:2627-2631`);
  **no URL/query seed override exists** (grep: only `?inst=` parsing,
  `:2367`). Fresh load ≡ same stream iff draw sequence is unchanged.
  No seed plumbing needed or wanted in S0.
- Frontage candidates consume **zero** draws; the guard consumes zero;
  the probe (§3.1) consumes zero by construction. The only frontage-loop
  draws are scale rolls on placement (`:3792`, one per pass). Therefore
  `seedAfterFrontage` must equal the LCG advanced exactly `pass` times
  from `seedBeforeFrontage` — the driver/Python side replicates the LCG
  (`s = s*16807 % 2147483647`) and asserts this. A mismatch proves the
  probe (or an upstream change) perturbed the stream: stop, do not ship
  numbers. (Generic-loop draws upstream differ pre/post F1 — that is
  expected and exactly why only the frontage-internal draw count, not
  the absolute seed, is asserted across the fix.)
- **Repeatability ×2:** two consecutive valid fresh-load runs must yield
  byte-identical census payloads after canonicalisation (sorted keys,
  coords 1 dp / dist 2 dp as emitted, driver block excluded). Hash =
  SHA-256 of canonical JSON. Mismatch triage order: (1) meta differs →
  rects race / data drift, discard; (2) `passFlags` differs → real
  nondeterminism or probe mutation, stop; (3) only `minDist` rounding
  differs → formatting bug in probe, fix before proceeding.

## 4. Top risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Rects race silently reseeds the guard set** (4 s, `:7016`; also fetch-error `:6996`). A slow machine produces a valid-looking but incomparable census. | Validity gate §3.2(4) with recomputed bGridN; `rectsSource` tag; discard-not-average. |
| R2 | **Post-hoc replay temptation.** Replaying from `__rsw.town.buildingBB` after load uses the collision-merged set (ghost drops `:2315`), not `bGrid` — counts would be wrong and irreproducible. | Capture inside `buildWorld` only (§3.1d); spec forbids lazy dump. |
| R3 | **Probe perturbs placement** (extra `rnd()` draw, or widened `clearDist` scan "fixing" false passes). | Zero-draw construction + LCG draw-count assertion §3.4; scan box identical to guard. |
| R4 | **Centre-cell false passes invisible** (`Grid.add:3438`): census pass ≠ truly ≥9 m clear. | Documented limit (§1); census claims guard-*scan* legality only. Fixing it is a separate lane. |
| R5 | **Perishability.** Post-F1, P₅₇₂ is unrecoverable except by revert; a botched S0 (invalid rects state, single run) burns the baseline. | ×2 valid-run hash equality required *before* F1 lands (§5 gate); archive JSON + hash. |
| R6 | **Generic-loop conflation.** Generic placed counts change legitimately post-fix (rnd stream, width flip) — asserting town-wide tree-count equality would false-fail the fix. | Census scope = frontage loop; generic = offline station replay only (frontguard §3). |

## 5. Slice order

| Slice | Work | Exit evidence |
|---|---|---|
| **S0a probe** | Land §3.1 (a–d) on current HEAD. Placement-neutral: no other line changes. | Diff confined to `clearDist` helper, meta stash, frontage-loop counters, freeze/expose, race tagging. |
| **S0b calibration** | One probe-on run: LCG draw-count assertion (§3.4); offline station replay 421/75/0 matches census stations; predicted bGridN matches meta. | Assertions pass; any failure stops the lane here. |
| **S0c census ×2** | Two valid fresh-load runs (§3.2). | Canonical hashes equal; payload archived (§3.3); P₅₇₂, P₇₂ recorded. **Gate: F1 must not land before S0c exits.** |
| **S1 isUS72 fix** | Parent/frontguard lane (both substring sites `:2754,:3775`). Probe stays. | Grep zero bare-`'72'` name tests in `web/game.js`. |
| **S2 rerun ×2** | Same protocol post-fix. | US-72 passFlags identical, stations 421→421; Co. 572 absent (75→0); hash-equal pair. |

## 6. Proof bar (S0 done = all of)

1. **Validity:** both runs `rectsLoaded=true`, `rectsN` and `bGridN`
   equal offline-recomputed predictions; attempts logged, no mixed runs.
2. **Repeatability:** canonical SHA-256 of run#1 == run#2 payload.
3. **Stations:** census 421 (US-72) / 75 (Co. 572) / 0 (all other names);
   per-record rows sum to per-name totals.
4. **Determinism:** `seedAfterFrontage` == LCG^(pass)(`seedBeforeFrontage`)
   in both runs (probe consumed zero draws).
5. **Baseline recorded:** P₅₇₂ (0 ≤ P ≤ 75) and P₇₂ passFlags archived
   in `docs/coverage/` with HEAD `726782d` (or successor) noted — before
   any F1 patch is applied.
6. **Clean run:** zero console errors; page reaches title state; GLB
   mode/visibility noted but not gated (census is capture-time).

> Skipped: browser run, all code edits (brief: cloud/light spec lane;
> boss heavy lane executes S0 next). Verified this pass: HEAD `726782d`;
> guard sites and line refs re-grepped at HEAD; record indices 58/394
> (Co. 572) and 19 US-72 records confirmed in committed `town.json`;
> rects 2439 / OSM 2557 / predicted merged bGridN 3665 recomputed
> offline. Risk the implementer must know: **the census is only valid
> captured inside `buildWorld` with rects loaded — a completed
> rects-timeout page can never be waited into validity; reload or stop.**
