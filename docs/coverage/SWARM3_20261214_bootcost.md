# SWARM3 2026-12-14 — Boot-cost measurement design (≤10% phone gate)

Scope: junction `rogersville-world` only, game HEAD verified `52dbde2`
(`52dbde2e157957ff08851b45701740ca68a660ce`, "guard census probe (inert)").
**Design only — no code edits, no browser run.** Question: how to prove,
before any grid/probe lands, that phone boot regression stays ≤10%
(cleargrid §7.4: "cold-load-to-title regression ≤10% vs pre-grid baseline,
same device") when placementsnap/census-style probes and a future
ClearGrid/collGrid each add boot work.

Evidence labels: **[C]** read in HEAD `52dbde2` · **[M]** prior-measured
(cited) · **[A]** arithmetic recomputed this pass over shipped data ·
**[T]** proposed target/threshold, owner ratifies · **[U]** unknown.

## Verdict: **DESIGN READY — instrument first, baseline second, gate third; no ≤10% claim is makeable today**

1. **No boot timing exists today [C].** Zero `performance.mark/measure`
   in `web/` game code (grep: 0 hits; `performance.now()` only at
   governor/input sites `game.js:2205,4135,5593`). perfarm0 said the same
   at its HEAD: "No `performance.mark` calls in `game.js`; transitions
   were polled every 0.25 s" (`SWARM3_20261214_perfarm0.md:86-90`).
2. **The watchdog stage flags do not exist yet [C].** `index.html:232-247`
   is still the old shim (errors → `#hud-veh`); grep `__rswBoot|__rswFatal`
   over `web/` + `index.html`: **0 hits**. The `__rswBoot.stage` 0/1/2
   design is spec-only (`SWARM3_20261214_watchdog.md:139-140,233-241` at
   `726782d`, still unlanded). Timing must piggyback that shim — extended
   in the same S slice — not assume it.
3. **Of the probes named in the brief, exactly one is live [C].**
   guardCensus **landed** at this HEAD (`clearDist :2670-2674`, freeze
   `:3814`). placementsnap (`placementSnapshot`) and ClearGrid/collGrid
   (`addBB`, `signedDistCapped`, `new Grid` beyond the two existing):
   **grep 0 hits in `web/`** — spec-only, so their boot cost today is
   exactly zero by construction, and any future cost must be gated
   *before* they land, not measured after.
4. **The only boot numbers in the repo are SwiftShader [M]** (perfarm0,
   HEAD `80d325f`, single run, 0.25 s poll upper bounds): title playable
   **2,891 ms**, world-visible (GLB + instancing) **20,609 ms** from nav
   start. Those prove stage *separation* matters (a ~17.7 s GLB tail after
   title in that environment), never a phone budget — perfarm0 caveats
   1+4 (`:117-119,127-128`): "SwiftShader ≠ phone", ±12–17% quantization.
5. **No phone baseline (B0) exists [U].** Therefore: S-slice lands inert
   marks → M-slice measures B0 on the owner's phone (Safari portrait
   ~390×844, the repo's primary target) interleaved A/B → only then do
   absolute per-stage budgets freeze. Relative gates (≤1.10× median) are
   binding from the first gated slice; absolute ms caps below are [T].

## Glossary (6)

| Term | Meaning here |
|---|---|
| Stage | A boot interval between two marks (fetch, buildWorld, merge, GLB-decode, instancing, …). Async legs overlap; stage wall-times need not sum to the endpoint. |
| Mark | One timestamped boot event stored in `__rswBoot.marks`. Primary source; watchdog-poll stamps are the labelled fallback. |
| Endpoint | A named finish line a gate applies to: `T_title` (cold-load-to-title), `T_peds` (ped-ready), `T_world` (world-visible, reported). |
| B0 baseline | The frozen pre-change phone measurement set (same device/protocol) every candidate is gated against. Does not exist yet. |
| Valid run | A run passing the validity gate (§4): rects loaded, counts recomputed-equal, data bytes identical. Invalid runs are discarded, never compared. |
| Noise floor | Baseline-vs-baseline median spread under the identical protocol. If the floor exceeds ~5%, a 10% gate cannot be read honestly yet. |

## 1. Boot-stage audit at `52dbde2` (file:line) — what boots cost today, by stage

Payloads on the critical path **[C/A]** (sizes this pass): `three.module.js`
1,358,975 B + `game.js` 311,602 B + ~105 KB local siblings (`base.js`
31,653, `survival_hud.js` 17,899, `scavenge.js` 13,498, `instancing.js`
11,118, `entrance.js` 10,884, …) → `town.json` 2,010,306 B (510 roads /
23,974 pts, 2,557 buildings / 21,276 verts **[A]**) ∥
`web/blender_buildings.json` 193,063 B (2,439 rects **[A]**) ∥
`web/ground.bin` 12,131,682 B → GLB 41,255,320 B (post-title, see S4).

| Stage | Sites [C] | Work today (counts are [A] over shipped data; ms are [U] on phone) |
|---|---|---|
| **S0 nav→graph** | shim `index.html:232-247`; importmap `:248-255`; modules `:256-285`; imports `game.js:16-27`; renderer `:259-265`; `__rsw` creation `:271` | Module graph fetch+eval (all-or-nothing), then ~6,700 lines of top-level defs/rig builds run before the first fetch at `:7014`. `__rsw` at `:271` proves only "renderer constructed" — too late and too weak to time anything (watchdog §audit #5). perfarm0 [M]: `__rsw` poll-stamp 516 ms (SwiftShader, localhost). |
| **S1 fetch** | rects `:7014-7016`; ground `:7018-7029` (fire-and-forget, non-fatal); town `:7031-7037` raced vs rects **or 4 s timeout → null** | town.json 2.0 MB parse is on the title path; rects 193 KB usually wins the race locally, loses silently on a slow phone (OSM-only town, different grid sizes — validity gate §4). ground.bin 12.1 MB fetch contends for bandwidth, lands whenever. |
| **S2 `buildWorld` (sync)** | `buildWorld :3363-3823`, called `:7041` | The big pre-title CPU block. Sub-costs below; no sub-stage is timed today. |
| ↳ terrain | `:3387-3403` | Plane ≤220×220 segs (~48,400 verts), `groundHeight` per vertex + `computeVertexNormals`. Sampler may later be swapped by ground.bin `:7024-7027` (race, loadflow §trap 5). |
| ↳ buildingBB | `:3408-3418` | 2,557 polys / 21,276 verts bbox pass. |
| ↳ **bGrid build** | `new Grid(28) :3426`; rectBBs `:3439`; kept-OSM filter `:3441-3442` (`rectBBs.some(...)` per in-terrain building); fill `:3445` | Worst-case filter ≈ **5.90M bbox compares** (2,418 in-terrain × 2,439 rects **[A]**; `.some` short-circuits the average) + 2,439 rect BBs (4 verts each) + **3,665 centre-only inserts** rects-loaded (1,226 kept + 2,439) vs 2,557 OSM-only **[A]**. This naive O(n·m) filter — not the inserts — is the grid-build cost driver today. |
| ↳ rGrid build | `new Grid(28) :3448-3454` | **12,109 inserts** (every 2nd road pt, 510 roads) **[A]**. |
| ↳ findDowntown + meshes + guards | `findDowntown :3457`; water/roads/buildings/props loops; guard sites r=3.0/11/9 (cleargrid §1 table) | Candidate-dependent scans; the `rnd()` draw fingerprint lives here (placementsnap §1: 11 draw sites, all in `buildWorld`). Untimed. |
| ↳ **guardCensus (live probe)** | `clearDist :2670-2674` def; frontage loop `:3784-3812`; freeze `:3814` | **496 stations** (US-72 + Co. 572) **[A]**. Delta vs pre-census ≈ **zero extra scans**: `clearDist` walks the identical `forNear` box as `clearOfBuildings :2663-2667` (which also never early-breaks) — added cost is per-station cum-rebuild per record (19 US-72 records), `toFixed`/object alloc on fails only, and passFlags concat. The census is the *model* for an inert probe: scan-identical, zero `rnd()` draws (HEAD commit message). |
| **S3 merge + title** | `initSurvival/initBase :7050-7051`; **`mergeBlenderCollision :2260-2330`, called `:7053`**; `state.mode='title' :7064`; first `requestAnimationFrame :7079` | Merge is a second O(n·m) lump: **6,236,523 inner iterations** (2,557 × 2,439 **[A]**), hypot-gated at 60 m (`:2295-2306`), + `polyArea` over all verts both sets, then array replacement + 2,439 pushes (`:2325-2330`). Likely the #2 pre-title CPU cost after `buildWorld` proper — and today it is **invisible inside the lump** between `:7041` and `:7064`. Title (`:7064`) is the cleargrid ≤10% endpoint. |
| **S4 async tail (post-title)** | `loadCars().then(placeCars+initTraffic) :7067-7076`; `loadBlenderMap() :7077`; `initPlayerVehicles() :7078` | Runs *after* title, three legs concurrently. **None of this is in `T_title`** — gating only `T_title` would let unlimited cost hide here (Risk 1). |
| ↳ cars+traffic | `loadCars :1574-1586`; `placeCars :1589-1618` (clone+material-clone per mesh `:1596-1607`); `buildTrafficGraph :1635-1677`; `initTraffic :1713-1777` | Graph over all non-path polylines (419 roads ≥40 m, 200,688 m centreline **[A]**): 3×3-cell `nodeFor` scan per vertex (≤23,974 pts) + 12 car clones with per-mesh material clones. Stats already logged (`trafficStats :1771-1776`). Glb-file sizes [U] here. |
| ↳ GLB + instancing | `loadBlenderMap :2344-2410`: fetch+meshopt decode `:2347`, sync traverse `:2349-2356`, instancing `:2390` (`instancing.js:99-243`) | perfarm0 [M, `80d325f`]: 21,874→4,044 mesh calls map-wide, 19,442 meshes → 1,612 groups / 458 cells; `__rsw.blenderMap :2358` and `__rsw.instancing :2391-2399` set **inside the same sync callback** — no poll can split decode from instancing (perfarm0 `:97`). Instancing suspects [C]: full `updateMatrixWorld :114`, traverse-collect `:124-144`, per-mesh `parent.children.indexOf :202` + `remove :204`, `computeBoundingSphere :209` per group. This leg is why `T_world` (20.6 s SwiftShader) must be reported, not gated, for grid slices. |
| ↳ vehicles+peds | `initPlayerVehicles :1115-1152` (`Promise.all` loadAsync `:1121,1129,1132`, rig swaps `:1140-1147`, `initPedestrians()` `:1148`); `buildPedPaths :1912-1932`; ped clones `:1988-2025` | **Where ClearGrid would land**: `buildPedPaths` has *no grid at all today* — linear cum/minD scans over 419 eligible roads + sort (`:1915-1931`), then 8× `cloneSkinnedScene`+Mixer. Cleargrid §3.6 [A-model]: build ≈13–18k `addBB` pushes post-merge (~3.66k polys); scoring ≈400k queries @1 m → ~52k candidates, ~8k exact polys. That whole pass delays **peds, not title** (title already set `:7064` before `:7078`) — hence the second endpoint `T_peds`. |

**Probe cost ledger (today):** guardCensus = live, ≈scan-free delta
(above). placementsnap stash = not landed, cost 0; proposed form is one
`JSON.stringify` at `:3823` (placementsnap §2.1) — grindSpots-sized, must
be stage-timed when landed. ClearGrid/collGrid = not landed, cost 0.

## 2. Instrumentation spec (S-slice; snippets NOT applied)

Design rule carried from guardcensus/placementsnap/watchdog: **permanent
inert instrument, scan-identical neighbours untouched, zero `rnd()` draws,
zero DOM reads/layout, never throws** (a cached pre-instrument shell must
boot exactly as today). One classic-script shim store (survives graph
failure) + ≤14 one-line marks + on-demand dump. No `PerformanceObserver`
(async, extra boot work, Safari variance — rejected).

**Shim (extends `index.html:232-247`, same placement, ES5):** create
`window.__rswBoot = { t0, stage: 0, stage1At: 0, marks: [], culprit, msg }`
plus `window.__rswMark(name)` — tries `performance.mark` when available,
always appends `{name, t: round1dp(now-t0), src}` to the array, whole body
in try/catch. `t0` = `performance.now()` at shim execution (classic script
runs before both deferred modules `:256,285`); fall back to `Date.now()`
deltas if `performance.now` is somehow absent. Also expose
`__rswBoot.dump()` returning a JSON string (stage diffs computed there,
on demand — zero boot cost). If the watchdog S1 shim lands first, this
extends *that* object (its `stage1At` poll stamp becomes the `src:'poll'`
fallback row); do not create a second global. Nav-to-shim gap is recorded
separately from Navigation Timing (`responseStart`/`domContentLoaded`,
perfarm0 `:94-95` method) — label the clock per row, never mix silently.

**Mark sites (allowlist; each is one guarded call):**

| Mark | Site [C] | Splits |
|---|---|---|
| `g1-graph` | after imports `:27` (watchdog stage-1 line) | S0 graph-eval proof |
| `renderer` | after `__rsw` creation `:271` | top-level lump before fetches |
| `fetch-start` | before `:7014` | eval tail (rigs/textures `:271→7014`, currently one lump) |
| `town-fetched` / `rects-resolved` | `:7035` race branches (source already tagged `:7036`) | fetch latency vs 4 s race loss |
| `ground-done` | `:7023` assignment (async leg, labelled) | bandwidth contention witness |
| `bw-enter` / `bw-grids` / `bw-census` / `bw-end` | `:3363` / after `:3454` / at freeze `:3814` / before `return :3823` | bGrid+rGrid+filter vs census vs mesh loops |
| `town-built` | after `:7052` (survival/base inits) | pre-merge lump |
| `merge` | after merge call `:7053` (or inside `:2330`) | the 6.24M-scan lump |
| `title` | beside `state.mode='title' :7064` (watchdog stage-2 line) | **`T_title` endpoint** |
| `cars` / `traffic` | `loadCars` resolution `:7067` / end of `initTraffic :1777` | S4 leg 1 |
| `glb-decoded` / `instanced` | callback entry `:2348` / after instancing block `:2399` | decode vs instancing (unsplittable today) |
| `vehicles` / `peds` | after `Promise.all :1132` / after `initPedestrians :1148` (log site `:2027`) | **`T_peds` endpoint** lands here |
| `first-frame` | first `frame()` render `:7001` | playable steady state |

Failure semantics: a graph 404 leaves `__rswBoot` existing with `stage:0`
+ `t0` (time-to-death is itself diagnostic); a town failure leaves
`g1-graph`+`fetch-start` as the last marks. The watchdog deadlines
(10/25 s, 20/60 s, watchdog `:209-214`) stay the *fatal* trigger —
marks never fatal, never banner.

## 3. Budget spec

Two budget kinds; never conflate. **(a) Failure deadlines** already
spec'd (watchdog 10/25 s stage-0, 20/60 s stage-1, ratify on phone) —
not perf budgets. **(b) Regression budgets** below.

| Gate | Endpoint / stage | Bar | Status |
|---|---|---|---|
| Global (binding, every boot-touching slice) | `T_title` median, candidate vs B0 | **≤ 1.10×** — cleargrid §7.4 verbatim, generalised | Binding once B0 exists |
| Global (binding) | `T_peds` median | **≤ 1.10×** — ClearGrid/pedside land here post-title; without this gate the ≤10% proof is vacuous for the grid | Binding once B0 exists |
| Reported (warning) | `T_world` median | Report always; >1.10× triggers investigation, not auto-fail (41 MB fetch + decode variance swamps grid signal) | Advisory |
| Per-stage soft gate | each sync stage median (`bw-*`, `merge`, fetches) | ≤ 1.25× stage baseline **or** baseline +100 ms, whichever is larger [T] — catches a grid cost hiding inside a lump while the endpoint passes on noise | [T] ratify with B0 |
| ClearGrid build+score | inside peds stage | ≤500 ms on device class, else pedside 2 m sampling (cleargrid Risk 6 precedent) + counters `entries ≤20,000`, `occupied ≤12,000` (cleargrid §7.4) | [T] + [M]-model counters |
| placementsnap stash | inside `bw-end` stage | ≤25 ms [T] (one stringify; measure, redesign if breached) | [T] |
| Instrument itself | all marks combined | Arithmetic ≪1 ms (≤15 array pushes + try/catch); identical in both A/B arms so it cancels in the ratio — no separate leg needed, stated not assumed | [A] |

Absolute stage budgets freeze **from B0 medians** (budget = f(measured
stage)), not from SwiftShader: perfarm0's 2,891/20,609 ms are
single-run software-renderer poll upper bounds at a stale HEAD — using
them as phone budgets would be fabrication.

## 4. Regression gate method (same-device A/B)

Mirrors perfarm0 honesty + placementsnap fresh-context protocol +
perf-spike §5 phone protocol. Desktop/SwiftShader runs are supporting
counters only, never the gate.

1. **Arms.** Gold = paired HEADs (baseline `52dbde2`-descendant without
   the change vs candidate), served from separate origins/ports, same
   browser/device, data SHA-256 logged per arm (skew = invalid pair).
   An in-build `?grid=off` toggle measures *instrument/probe overhead
   only* — it is not a substitute arm for the grid itself.
2. **Runs.** Same physical phone, iOS Safari, portrait ~390×844.
   n ≥5 valid runs/arm (7 preferred), **interleaved ABAB…** to cancel
   thermal/network drift; record run order + wall timestamps so drift
   stays visible. Cold arm = cache cleared/fresh private context
   (state which); warm arm reported separately. Same host/network for
   both arms (local LAN server for CPU-stage isolation; one hosted cold
   run as sanity — fetch stages will differ, CPU stages should not).
3. **Validity gate (before any comparison).** Run valid iff
   `rectsSource === 'loaded'` (tag exists `:7036-7037`), `bGridN` equals
   the driver-recomputed expectation from served bytes (guardcensus
   §3.2 / placementsnap §3.2 method — never hardcode 3,665), and the
   candidate's own counters are present (e.g. `clearGridStats`). Invalid
   ⇒ discard + retry (bounded), never average, never compare branches:
   a rects-lost candidate builds a *smaller* town and would fake a pass.
4. **Read.** Poll `__rswBoot` (250 ms, perfarm0 pattern) until `title`
   and `peds` marks exist, then `dump()` once — marks are retroactively
   precise; poll stamps are upper bounds and labelled as such. Record
   per run: device/iOS/Safari, HEAD + data hashes, all stage ms,
   `rectsSource`/`bGridN`, `__rsw.instancing` stats, `trafficStats`,
   `renderer.getPixelRatio()` at title (governor confound, `:260`).
5. **Statistics.** Report per-run table + per-endpoint/stage median,
   min, max. Gate on **median ratio** (≤1.10× endpoints, §3 stage bars).
   No t-test theatre on n=5–7. **Baseline-baseline leg first:** two
   baseline batches must agree within ±5% median or the harness is
   invalid (noise floor [U] until measured) — fix environment/host,
   raise n, do not judge candidates against a noisy floor.

## 5. Top risks

1. **Endpoint gaming (cost shifted past title).** ClearGrid scoring
   lands in `initPedestrians :1148`, *after* `state.mode='title' :7064`
   — a title-only gate passes while ped-readiness regresses unboundedly.
   Mitigation: dual endpoints `T_title` + `T_peds`; `T_world` reported.
2. **Rects race manufactures the result.** The 4 s race (`:7037`) makes
   town size machine-dependent; OSM-only runs are cheaper *and* different.
   Mitigation: §4 validity gate + recomputed counts; persistent invalid
   = environment bug to report, not a candidate pass.
3. **Network dominates the %.** 41 MB GLB + 12 MB ground + 2 MB town:
   fetch variance can exceed 10% alone on hosted serving. Mitigation:
   marks split fetch/CPU/decode; gate CPU stages on same-host runs,
   report hosted cold separately.
4. **Sync blockage blinds polling (not marks).** `buildWorld`/merge/
   instancing block the main thread; external polls stamp late
   (perfarm0 upper bounds). Marks execute in-thread and dump
   retroactively — read marks, never poll-times, for stage budgets.
5. **Instrument becomes a participant.** A mark helper that calls
   `rnd()`/`forNear`/DOM reads would perturb placement (the exact
   failure placementsnap's tripwire exists to catch). Mitigation:
   allowlisted sites only (§2), static tripwire (§6 S), guardCensus
   payload hash unchanged pre/post instrument.
6. **Async-tail contention.** S4 legs overlap (cars/traffic ∥ GLB decode
   ∥ vehicles/peds); per-leg walls overlap and contend for the main
   thread. Mitigation: gate endpoints + sync stages; treat individual
   async-leg walls as witnessed, not summed.
7. **Thermal/governor drift.** Repeated cold loads heat the phone; the
   governor already steps pixelRatio/shadows under load (perfarm0
   governor readouts). Mitigation: interleaving, order logging,
   pixelRatio recorded per run.
8. **Safari unknowns.** `performance.mark` availability and module-
   failure surfacing vary (watchdog unknowns 1–3); the shim array store
   is primary, marks are enhancement. Proof of the failure path is a
   phone test (watchdog proof #1–#12), desktop supporting only.

## 6. Slices

| Slice | Work | Exit |
|---|---|---|
| **S — instrument** | §2 shim extension (coordinate with watchdog S1: one `__rswBoot`, or land together) + allowlisted marks + `tests/test_bootmarks.py` tripwire (sites allowlisted, helper free of `rnd(`/`forNear`/DOM reads — placementsnap §4 pattern). Zero behaviour change otherwise. | Tripwire green; guardCensus ×2 payload hash identical to pre-instrument; healthy load shows no banner/soft line (watchdog control). |
| **M — phone B0 + gate** | Owner-phone B0 per §4 (cold + warm, interleaved batches, B-B noise-floor leg); freeze §3 absolute bars from B0 medians; wire gate into ClearGrid CG1/CG2 and placementsnap P0 slices (their counters feed `__rswBoot` stages). Desktop/SwiftShader B0 as supporting evidence. | B0 table archived beside this doc; noise floor ≤5% demonstrated; §3 bars ratified/frozen. |
| **L — only if budgets breach** | Structural, out of this doc's scope, chosen by measured stage: index the merge scan (6.24M → spatial, reuse grid primitive) if `merge` dominates; chunk/yield instancing per bucket (`instancing.js:171-224`) if `instanced` dominates; start GLB fetch at module top (loadflow M-slice) if fetch dominates. **Bootcost measures; it does not pre-build these.** | Each gets its own spec + §4 gate before landing. |

Slice-order rule: **M's B0 must exist before ClearGrid CG2 (pedside
wiring) or placementsnap P0 can claim a ≤10% proof** — CG1/P0 may land
behind the S instrument with counters printed, but their proof bars
(cleargrid §7.4, placementsnap §5) stay open until the §4 table exists.
Note CG1's build site decides its endpoint: built in `buildPedPaths`
(cleargrid §3.5) it gates `T_peds`; built in `buildWorld` for stats it
additionally gates `T_title`. Pin the site in the CG1 slice.

## 7. Proof bar (all binding unless marked)

1. **Inertness:** tripwire green; `guardCensus` canonical hash identical
   instrumented-vs-not (same HEAD data, rects-loaded, ×2 pattern);
   zero console errors; marks add no `rnd()` draws (static leg).
2. **Noise floor:** phone B-B median `T_title`/`T_peds` ratio within
   ±5% across the two baseline batches, raw per-run table published.
   Breach ⇒ harness invalid, stop — do not gate candidates.
3. **Candidate table:** per-endpoint + per-stage medians, both arms,
   validity fields equal (`rectsSource`, recomputed `bGridN`, data
   SHA-256, HEADs). Endpoints ≤1.10×; sync stages within §3 soft bars.
4. **Slice-specific counters:** ClearGrid `entries/occupied/buildMs` +
   candidate/exact percentiles (cleargrid §7.4); placementsnap stash
   stage ≤25 ms [T] with placementsnap §5 identity legs unaffected.
5. **Failure-path diagnostic:** broken module graph on phone (watchdog
   proof pattern) ⇒ `__rswBoot` present, `stage:0`, `t0` recorded, last
   mark names the death interval; healthy control shows no banner.
6. **Negative control:** throwaway tree with a deliberate ~300 ms
   busy-loop inside the grid/census stage **must FAIL** the gate with
   the stage localized. A gate that passes this proves nothing
   (placementsnap §5.5 precedent). Control tree discarded, never committed.
7. **No SwiftShader gating (standing):** desktop/headless timings in the
   report are labelled supporting evidence; the gate verdict cites only
   the same-device phone medians.

---
Skipped: no code applied, no browser/phone run (lane). Stage ms on any
real device remain [U] until the M-slice B0; counts marked [A] were
recomputed this pass over shipped `town.json` + `blender_buildings.json`
(2,557 OSM / 2,439 rects / 3,665 bGrid / 12,109 rGrid / 496 stations /
419 ped-eligible roads — recompute at gate time, never hardcode).
Risk the user must know: **until B0 exists, every "≤10%" statement about
grids or probes — including cleargrid's own §7.4 bar — is a protocol
without a baseline.** The instrument slice is ~15 lines; the phone
session is the long pole, and it is the owner's device time, not code.
