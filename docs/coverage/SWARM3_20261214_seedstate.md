# SWARM3_20261214 — seedState exposure + RNG stream audit

Repo: rogersville-world junction only. HEAD `52dbde2` verified (`git rev-parse --short HEAD` + commit "guard census probe (inert): clearDist scan-identical instrumentation + rects-source tagging, zero rnd draws"). Light pass: targeted reads/greps of `web/game.js`, `web/entrance.js`, prior lanes `SWARM3_20261214_guardcensus.md` (§3.4), `SWARM3_20261214_placementsnap.md` (§1-2), `SWARM2_20261214_ai_scenarios.md` (§1.0 H0/H1, §3). **No code edited, no browser run** (counts below are from a Python grep script over `web/`, executed this pass).

## Verdict

`seedState` (Park–Miller LCG, `web/game.js:2627-2631`, init `1`, never reset, no URL override) has **zero direct `__rsw` exposure and no setter** — but since HEAD `52dbde2` it is **indirectly exposed frozen**: `guardCensus.meta.seedAfterFrontage` (`:3813`, published `:3814`) equals the final value, because no `rnd()` call exists between `:3813` and `return` (`:3823`). All 10 `rnd()` call sites are placement-only inside the single synchronous `buildWorld` (`:3363-3824`, sole call `:7041`); runtime AI/traffic/peds/Hollow use the separate unseeded `Math.random` stream and can never perturb it. **Safe exposure = frozen read-only copy at return** (placementsnap string spec, or a 3-line `seedStateFinal` number), never a setter for the placement stream. Same seed ⇒ same town *placement decisions* iff the rects branch is the same — the 4 s rects race (`:7035-7037`) is the only nondeterminism in the stream. **Do not migrate the placement LCG to mulberry32** (zero benefit, invalidates every baseline); mulberry32 belongs only to the specced AI stream (SWARM2 §3, H0 `?aised=`).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Draw | One `rnd()`/`Math.random()` advance of a stream. |
| Placement stream | The `seedState` LCG; town-gen decisions only, inside `buildWorld`. |
| AI stream | Traffic/ped/Hollow decisions; today `Math.random`, specced as mulberry32 (SWARM2 §3). |
| Cosmetic draws | Randomness with no gameplay/placement effect (texture speckle, audio noise, anim phase). |
| Frozen exposure | A number/string copied at capture time onto `__rsw`; writing it back cannot reach the live variable. |
| Live getter | `Object.defineProperty(__rsw,'seedState',{get:…})`; reads current value, no setter if none defined. |

## Consumer inventory (HEAD `52dbde2`, file:line)

### A. Placement stream — `rnd()` definition `web/game.js:2628-2631` (11 `rnd(` hits incl. def; 10 call sites, all in `buildWorld`)

| Lines | Category | Draw(s) | Conditional? |
|---|---|---|---|
| `:3681` | Shopfront bench gate | `< 0.34` per shopfront | Unconditional per building reaching sign-spot code |
| `:3685` | Shopfront grind gate | `< 0.16` | Unconditional (same iteration) |
| `:3688` | Handrail vs ledge | `< 0.5` | Only if `:3685` passes |
| `:3743` | Roadside tree skip (`plant` roads) | `< 0.34` → `continue` | Per station |
| `:3744` | Roadside offset | `width/2 + 4.2 + rnd()*6` | Only if not skipped; drawn **before** the `:3746` clear-check |
| `:3747` | Tree scale | `0.85 + rnd()*0.55` | Only if `clearOfBuildings(…,11)` passes |
| `:3748` | Tree kind | cypress `<0.45` / oak `<0.93` / dead | Same condition |
| `:3763` | Downtown sign skip | `< 0.45` → `continue` | Per station under downtown/`total>60` gate (`:3761`) |
| `:3770` | Sign side | `< 0.5 ? 1 : -1` | Only if not skipped |
| `:3810` | US-72 frontage oak scale | `1.5 + rnd()*0.7` | Only on guard pass (`clearDist ≥ 9`, `:3808`) — the census-counted draw |

`seedState` itself: decl `:2627`, LCG body `:2629-2630`, reads only `:3783` (`seedBeforeFrontage`) and `:3813` (`seedAfterFrontage`). No other file in `web/` references it (script-verified).

### B. Runtime AI — `Math.random` in `web/game.js` (17 draws on 16 lines; stream separate from A)

| System | Lines | Draws |
|---|---|---|
| Traffic init (`:1713`, called async `:7073`) | `:1754` cruise `7+rnd*5`; `:1763` near-edge pick; `:1764` fallback edge; `:1766` dir + s (2 draws, 1 line) | 5 |
| Traffic runtime | `:1705` `randomEdgeNear` try-pick (≤60/80 tries, called `:1858`); `:1837` junction edge; `:1860` respawn dir; `:1861` respawn s | 4 |
| Ped init (`:1982`, called `:1148`) | `:2020` path; `:2021` s; `:2022` dir (ped 0 deterministic, `:2010-2018`) | 3 |
| Ped runtime relocate (`:1964`) | `:1969` path try; `:1971` s try (loop ≤80, variable count); `:1979` dir | 3 |
| Hollow spawn (`:6836`) | `:6837` angle; `:6838` radius `24+rnd*14` | 2 |

### C. Cosmetic — `Math.random`, leave unseeded (5 lines, 6 occurrences)

`:2006` ped walk-clip phase · `:2590`+`:2592` (×2/iter) grass speckle, 2600 iters, `grassTexture()` called **inside** `buildWorld` at `:3379` · `:5647` audio noise buffer (full `sampleRate` loop) · `:6848` Hollow bob phase.

### D. Other files

`web/entrance.js:47-50,57-58,63` — 7 occurrences, entrance-board canvas weathering only. `web/three.module.js` — 21 occurrences, vendored, excluded. Python-side generators are out of this lane (no `rnd()` consumer there affects the web stream).

## Determinism audit (draw order across loads)

1. **Entry is always 1.** Fresh module load re-inits `seedState=1` (`:2627`); the only URL param parsed is `?inst=` (`:2367`). No `?seed=` exists today.
2. **Order is fixed and synchronous.** `buildWorld` (`:3363`) runs once (`:7041`), no `await` inside; building/road loops follow `town.json` array order. First draw is `:3681`; nothing before `buildWorld` draws. Traffic init is *after* build, async via `loadCars().then` (`:7067-7073`), and uses `Math.random` — structurally incapable of perturbing the placement stream.
3. **Conditional draws are guard-determined**, hence deterministic given the same `bGrid`: `:3744` always follows a non-skip at `:3743`, but `:3747-3748` are skipped when `clearOfBuildings` rejects (`:3746`), and `:3810` fires exactly once per frontage pass — which is why the guardcensus driver can assert `seedAfterFrontage == LCG^pass(seedBeforeFrontage)` (guardcensus §3.4).
4. **The one real nondeterminism: the rects race.** `buildWorld(data, rects)` receives rects only if `blenderRectsP` beats the 4000 ms timeout (`:7035-7037`). `gridBBs` differs (`rectsLoaded`/bGridN in `fcMeta:3446`), guard outcomes flip, draw counts diverge → different trees/benches/signs from the same seed. HEAD `52dbde2` now tags `rectsSource` (`loaded|fetch-error|timeout|unknown`), so an invalid run is *detectable*, never silently comparable.
5. **Town ≠ pixels.** `grassTexture()` draws `Math.random` inside the build (`:3379`), so rendered ground texture is never byte-identical across loads even when `seedState` matches. `seedState` equality fingerprints *placement decisions only* (placementsnap §5.5) — do not overclaim render determinism.
6. **AI is not deterministic today at all** — `Math.random` everywhere in §B, plus variable-count try-loops (`:1705`, `:1969`) whose draw count depends on player position. Seeding (SWARM2 §3) makes it reproducible only under scripted stepping (H1 `stepAi`), not free play.

**Cross-load answer:** same seed (always `1`) → same town placement **iff** same rects branch + same `town.json` + same code. There is currently no way to load a *different* town.

## Exposure safety

| Option | Verdict |
|---|---|
| **Frozen snapshot at return** — placementsnap `__rsw.placementSnapshot` JSON string (spec unlanded, 0 hits in `web/`) incl. `seedState`, or minimal `__rsw.seedStateFinal = seedState` before `:3824` | **Recommended (S).** Capture-time copy; probe writes to the copy falsify evidence only, never the town. String additionally bundles rects/spawn/grindSpots so one field gates validity. |
| **Existing `guardCensus.meta.seed{Before,After}Frontage`** (`:3446,3783,3813-3814`) | Keep as cross-check. Already shipped; covers only the frontage segment, and is a plain mutable object (copy-only risk). `seedAfter` == final **today** solely because no draws follow it (see R5). |
| **Read-only live getter** `defineProperty(__rsw,'seedState',{get:()=>seedState})` | Safe against mutation (no setter; module assignment to a getter-only prop throws in strict mode), but exposes mid-build values — driver must gate on `guardCensus.complete`. Redundant once frozen copy lands; only justified for diagnosing a hung build. |
| **Setter / `__rsw.setSeedState(n)`** | **Reject for placement.** Post-build it is inert (no consumers remain) so its only effects are harmful: a pre/during-build poke silently desyncs the town and breaks the census LCG assertion; it also creates a shipped cheat/variant surface with no re-entry plumbing to make it useful. |
| **Boot param `?townseed=`** (parsed before `:7041`, validated `1..2147483646`, default 1) | The only acceptable *setter-shaped* seam if variant towns are ever a product want — same pattern as SWARM2's `?aised=`. Not recommended now (L slice below). |

## Top risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | Rects race silently reseeds guards (draw-count divergence) | Gate drivers on `fcMeta.rectsLoaded && rectsSource==='loaded'`; discard-not-average (guardcensus R1). |
| R2 | A future setter/live-mutable exposure lets a probe poke mid-build and invalidate the town + census | Frozen copy only; static grep tripwire: no `__rsw.*[Ss]eed` assignment except the snapshot write. |
| R3 | Mulberry32 migration of the placement LCG changes every threshold outcome → whole-town layout churn, all baselines (census, placementsnap goldens) invalid, for no quality gain at ~10²-10³ draws. Park–Miller is exact in JS doubles (`(2^31-2)*16807 ≈ 3.6e13 < 2^53`) and cross-engine identical. | Keep LCG for placement permanently; mulberry only for AI stream. |
| R4 | Single shared AI stream + variable-draw try-loops (`:1705` ≤80, `:1969` ≤80): inserting one roll shifts all downstream rolls; free-play traces diverge by player path regardless of seed | Accept per SWARM2 §3 caveat; per-subsystem streams (traffic/ped/Hollow) are the M-slice upgrade if churn bites. |
| R5 | `seedAfterFrontage == final` is coincidental (zero draws `:3814-3823`). Any future `rnd()` added after the frontage loop silently breaks that identity while the guardcensus assertion still passes | Snapshot at `return` (immune); tripwire asserts no `rnd(` between `:3813` and return, or retire the identity once the snapshot lands. |
| R6 | Cosmetic draws interleaved with AI draws in the same functions (`:2006` between ped-init draws; `:6848` right after Hollow spawn draws) — a naïve blanket `Math.random→aiRnd` swap couples anim phase/noise into AI determinism | Swap exactly the 17 AI draws (§B); verify cosmetic occurrences (6) remain `Math.random`. |
| R7 | Overclaiming: `seedState`/`placementSnapshot` equality proves placement, not render identity (grass `:3379`, entrance weathering) | Proof bar wording fixed to placement fields only. |

## Slices

| Size | Slice | Exit evidence |
|---|---|---|
| **S** | Frozen exposure: land placementsnap stash at `:3823` (preferred — one lane already specced, bundles validity fields); micro-fallback = `window.__rsw.seedStateFinal = seedState;` (3 lines). Plus static tripwire `tests/test_seedstate.py`: stash/snapshot written exactly once before `return`, contains no `rnd(`, no `seedState =` write outside `:2627/:2629`, no `__rsw` setter for seed, `rnd()` call-site count == 10 all within `buildWorld`. | Tripwire green in `python -m pytest tests -q`; `grep __rsw.*[Ss]eed` shows capture writes only. |
| **M** | AI seeded stream per SWARM2 §3/H0: mulberry32 + `?aised=` boot parse (before `initTraffic`/`initPedestrians`), swap exactly the 17 draws in §B, leave §C/§D untouched. (H1 `stepAi` remains its own lane.) | `grep -c Math.random web/game.js` drops 23 → 6 occurrences (cosmetic only); same `?aised=` ×2 → `trafficStats.speeds` identical (`:1771-1773`); different seed → differs. |
| **M** | Per-subsystem AI streams (separate mulberry instances seeded from one master) if single-stream churn bites in scenario work. | Scenario trace hashes stable across unrelated subsystem roll additions. |
| **L** | Variant towns: `?townseed=` boot param + full re-baseline (guardcensus census ×2, placementsnap goldens, `seedState` init plumbing). Only if product wants per-URL towns. | New baselines archived per seed; default seed `1` reproduces HEAD town bit-for-bit on placement fields. |
| **L (reject)** | Mulberry32 migration of placement stream. Not recommended at any size (R3); if ever forced, it is a new-town re-baseline project, not a refactor. | — |

## Proof bar (this lane done = all of)

1. **Exposure shape:** `grep` over `web/` shows zero `__rsw.seedState` setter and zero direct live `seedState` property; the gate field is a frozen capture (snapshot string or `seedStateFinal` number) written exactly once inside `buildWorld` before `return`, containing zero `rnd()` calls.
2. **Determinism ×2:** two fresh valid loads (`rectsLoaded=true`, `rectsSource='loaded'`, `bGridN` equal) yield equal frozen `seedState`, equal `grindSpots`/`spawn` (placementsnap canonical hash), and driver-side `seedAfterFrontage == LCG^pass(seedBeforeFrontage)` in both runs (guardcensus §3.4, unchanged).
3. **Invalid-run handling:** a rects-timeout/fetch-error load is discarded by the driver gate, never compared — mismatch triage starts at `fcMeta`, not at placements.
4. **Negative control:** `typeof __rsw.setSeedState === 'undefined'` and (if a getter is ever added) assignment does not change the captured value; poking the frozen copy fields does not alter `seedState`-derived placement on reload (fresh-load reset).
5. **AI separation:** placement stream untouched by M-slice AI work — same `?aised=` runs keep identical `seedStateFinal`; cosmetic `Math.random` occurrences remain exactly 6 in `game.js` + 7 in `entrance.js`.

> Skipped: browser runs, all code edits (brief: cloud/light spec lane). Verified this pass: HEAD `52dbde2`; all line refs re-grepped at HEAD (placementsnap/guardcensus line numbers predate `52dbde2` by ~9 lines — sites identical, numbers here supersede theirs); consumer counts from executed grep script (game.js: `rnd(` 11 incl. def, `Math.random` 23 occurrences; `seedState` reads only `:3783/:3813`). Risk the implementer must know: **`guardCensus.meta.seedAfterFrontage` being the final seedState is an accident of draw placement, not a contract — land the frozen snapshot at `return` before any new `rnd()` call is added downstream of the frontage loop.**
