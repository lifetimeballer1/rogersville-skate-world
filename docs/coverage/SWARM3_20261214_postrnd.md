# SWARM3_20261214 — post-frontage `rnd()` stream audit

Repo: rogersville-world junction only. HEAD `52dbde2` + boss batch4 uncommitted
(`M web/game.js`; dawn/lamp symbols present, e.g. `govLampOff`, `TOD_ORDER`
'Dawn'; diff grep: batch4 adds **zero** `rnd(`/`seedState`/`Math.random` lines).
Light pass: targeted reads/greps + executed Python counts over `web/game.js`.
**No code edited, no browser run.**

> Line-number warning: `web/game.js` moved **+15 lines mid-audit** under the
> concurrent batch (`seedAfterFrontage` :3817→:3832 between two reads this
> pass). All lines below are the final re-grep snapshot; cite/anchor by the
> quoted symbol text, never by number alone (see R5).

## Verdict

**The identity holds today and is one insertion away from silently breaking.**
Between the freeze `fcMeta.seedAfterFrontage = seedState;` (`web/game.js:3832`)
and `return { cx, cy };` (`:3842`) there are **0 direct `rnd()` calls and 0
transitive draws** — the whole tail (`:3833-3840`: census publish,
`props.mesh`, `extrasMesh`, `trees.mesh`, `addSigns(signSpots)`) consumes only
already-buffered geometry/textures. So `seedAfterFrontage` still equals the
final `seedState` at return (seedstate lane, R5). But nothing enforces it:
the guardcensus assertion (`seedAfter == LCG^pass(seedBefore)`) only checks
the frontage *segment* and keeps passing if a tail draw is added, while any
consumer equating `seedAfterFrontage` with the final seed then reads a stale
number with no error. **Recommendation: land both guards — (1) a frozen
return-time snapshot `seedStateFinal` as the truth of "final", and (2) a
symbol-anchored tripwire asserting zero `rnd(` in the tail slice — snapshot
alone leaves two diverging fields silently unequal; assert alone fossilizes
against legitimate future tail placement.** Every named candidate in the
brief (trees tail, signs, props) actually sits **before** the frontage loop;
traffic/ped init draws sit **after return** on the separate `Math.random`
stream and cannot advance `seedState` at all (§Inventory C/D).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Post-frontage tail | Statements after `seedAfterFrontage` assignment (`:3832`) to `return` (`:3842`). |
| Identity | The claim `seedAfterFrontage == seedState at return`; true today by draw placement, not by contract. |
| Draw | One `rnd()` (placement LCG, `:2643-2646`) or `Math.random()` (AI/cosmetic) advance. |
| Frozen snapshot | Number copied once at capture (`seedStateFinal`); later writes/draws cannot mutate the copy. |
| Tripwire | Static test that fails when a forbidden `rnd(` appears in the tail slice or its callees. |
| Segment delta | LCG advances between two snapshots (`seedBefore→seedAfter` = frontage passes; `seedAfter→final` = tail draws, must be 0). |

## Post-frontage draw inventory (file:line, snapshot above)

`rnd()` def `web/game.js:2643-2646` (`seedState` decl `:2642`, writes only
`:2644-2645`). Executed count: 11 `rnd(` hits incl. def = **10 call sites, all
inside `buildWorld` (`:3382-3843`)**; `seedState` reads only `:3802`
(`seedBeforeFrontage`) and `:3832` (`seedAfterFrontage`). `Math.random`:
23 occurrences in `game.js`, none of them `rnd`.

### A. The tail itself — `:3832-3842` (8 statements, 0 draws, direct + transitive)

| Lines | Statement | `rnd()` | `Math.random()` |
|---|---|---|---|
| `:3832` | `fcMeta.seedAfterFrontage = seedState;` | — (freeze point) | — |
| `:3833` | `window.__rsw.guardCensus = {complete:true, meta:fcMeta, byName:fcByName}` | 0 | 0 |
| `:3834` | `scene.add(props.mesh(paintMat))` → `Paint.mesh(material)` `:2499-2509` | 0 (body scanned) | 0 |
| `:3835-3836` | `extrasMesh = extras.mesh(paintMat); scene.add(extrasMesh)` | 0 (same body) | 0 |
| `:3837-3839` | `trees.mesh(paintMat)`, `castShadow=false`, `scene.add` | 0 (same body) | 0 |
| `:3840` | `addSigns(signSpots)` → `addSigns` `:3341-3360` → `signTexture` `:3289-3297` / `signTextTexture` `:3312-3336` | 0 (all three bodies scanned) | 0 |
| `:3842` | `return { cx, cy };` | — | — |

`Paint.mesh` only wraps the accumulated `pos/col/uv` arrays in a
`BufferGeometry`; `addSigns` only builds cached canvas/file materials and
planes. Neither draws. **Tail total: 0.**

### B. Named candidates from the brief — all pre-frontage (before freeze `:3802`)

| Candidate | Site(s) | Draws | Relative to frontage |
|---|---|---|---|
| Props (bench / grind gate) | `:3700` bench `<0.34`; `:3704` grind `<0.16`; `:3707` rail-vs-ledge `<0.5` (only if `:3704` passes) | 2 per shopfront + ≤1 conditional | Building loop, ~130 lines before frontage |
| Streetlights (`streetLight`) | `streetLight(props,…)` call in roadside loop | **0** — deterministic `lbox` geometry, no draw at site or in `streetLight` body | Same loop as trees |
| Roadside trees ("trees tail" proper) | `:3762` skip `<0.34`; `:3763` offset; `:3766` scale; `:3767` kind | Per plant station: 1, +1 if not skipped, +2 if `clearOfBuildings(…,11)` passes (max 4) | Loop ends `:3800`, before `seedBeforeFrontage` `:3802` |
| Downtown street-name signs | `:3782` skip `<0.45`; `:3789` side `<0.5` | Per downtown station: 1, +1 if not skipped (max 2) | Same loop, pre-frontage |
| Frontage oaks (the segment itself) | `:3802` freeze-before; `:3829` `1.5 + rnd()*0.7`; `:3832` freeze-after | **Exactly 1 per guard pass** (`clearDist ≥ 9`, `:3826-3829`) | Baseline: 496 stations − 5 fails = **491 draws** (executed LCG check: 491 advances from `seedBeforeFrontage=687374899` → `630765287 == seedAfterFrontage` ✓, `guardcensus_baseline.json` meta) |

Pre-frontage station totals (trees/signs) are guard- and anchor-dependent;
per-station formulas above are the quantified contract — do not hardcode a
town-wide total without replaying `town.json` through both loops.

### C. Post-return init — traffic/ped placement draws (separate stream, cannot touch `seedState`)

`buildWorld` sole call `:7085`; `initTraffic` (`:1728`) called `:7117` inside
`loadCars().then(...)` (`:7111+`) — strictly after return. `initPedestrians`
(`:1997`) called `:1163` in `initPlayerVehicles` (boot path, post-load).
Both use `Math.random` only; no shared state with the LCG exists to perturb.

| System | Draws | Quantified init total |
|---|---|---|
| Traffic init (`TRAFFIC_N=12`, `:1642`) | Cruise `:1769` (1/car); edge pick deterministic-index for `i<4` when `aheadNear`/`near` present, else `:1778` xor `:1779` (1); placement `:1781` (2) | 3/car base = 36, +1 per random-edge car (i≥4 always) → **44 typical**, 48 only if no near-spawn edges exist |
| Ped init (`PED_N=8`, `:1921`) | Walk phase `:2021` (1/ped, cosmetic); ped 0 placement deterministic (0); peds 1–7 `:2035` path, `:2036` s, `:2037` dir (3 each) | **29 max** (21 placement + 8 cosmetic), fewer if a template/clip `continue` fires first |
| Runtime (not init) | `randomEdgeNear` `:1720` (≤60 tries), junction `:1852`, respawn `:1875-1876`; ped relocate `:1984/:1986` (≤80 tries), `:1994` | Variable-count `Math.random`; post-return, irrelevant to identity |

Segment-delta summary: `seedBefore→seedAfter` = 491 (baseline);
`seedAfter→return` = **0**; return→traffic/ped init = 0 LCG draws by
construction (different stream).

## Identity-break risks

| # | Risk | Why it bites silently |
|---|---|---|
| R1 | Future direct `rnd()` in tail `:3833-3841` (lamp/dawn scatter, sign weathering, sway phase — batch4's exact neighborhood) | Census segment assertion still passes; `seedAfter≠final` with no error anywhere |
| R2 | Indirect draw via helper refactor: `Paint.mesh` / `addSigns` / `sign*Texture` gains an `rnd()` (e.g. canvas speckle copied from entrance weathering) | Tail text unchanged; a tail-only text tripwire misses it — callees must be scanned too |
| R3 | AI-seeding migration "unifies" streams and calls `rnd()` in `initTraffic`/`initPedestrians` | Stored `seedAfter` copy stays valid, but any *live* reading of `seedState` diverges post-return; frozen snapshot (not a getter) is the only safe shape |
| R4 | Mutable `guardCensus.meta` object overwritten by probe/consumer code | `seedAfterFrontage` field is writable today; snapshot must be a separate write-once field (`Object.defineProperty` `writable:false` is the S+ hardening) |
| R5 | Line-anchored tests/docs rot under concurrent batches | Observed +15 mid-audit; seedstate lane's `:3813/:3823` refs already stale vs `:3832/:3842`. Anchor on literal marker strings inside `buildWorld` |
| R6 | Snapshot landed but consumers keep reading `seedAfterFrontage` as "final" | Two truths diverge the day R1 happens; driver must assert delta=0 and treat nonzero as STOP, not auto-prefer either field |
| R7 | Rects race (unchanged from seedstate lane) flips guard outcomes → draw counts diverge | Snapshot equality across loads is meaningless unless `rectsSource='loaded'`; bundle validity or gate on it |

## Slices

| Size | Slice | Exit evidence |
|---|---|---|
| **S** | Return-time snapshot + tripwire: add `window.__rsw.seedStateFinal = seedState;` immediately before `return { cx, cy };` (1 line; S+ = `defineProperty` writable:false). Add `tests/test_postrnd.py`: slice `buildWorld` text between `'fcMeta.seedAfterFrontage = seedState;'` and following `'return { cx, cy };'` → assert 0 `rnd(`; assert bodies of `addSigns`, `signTexture`, `signTextTexture`, `Paint.mesh` contain 0 `rnd(`; assert snapshot written exactly once; assert `seedState` writes only in `rnd()` def. | `python -m pytest tests -q` green; `grep -n seedStateFinal web/game.js` = 1 capture write |
| **M** | Driver delta check: guardcensus/placementsnap driver asserts `advance(seedAfterFrontage, tailDraws) == seedStateFinal` with `tailDraws==0` expected, logs both fields + `rectsSource`; discard invalid-rects runs. | Two valid loads: delta 0, fields equal; deliberate scratch `rnd()` in tail → delta 1 + tripwire red (negative control, then revert) |
| **L** | Deliberate tail placement on its own stream: if post-frontage placement is ever wanted, seed a dedicated tail LCG from `seedAfterFrontage` (new variable, never `rnd()`) and re-baseline census expectations (`tailDraws` becomes a named nonzero constant). Variant towns `?townseed=` stays its own L (seedstate lane); do not fold into this guard. | Tail additions land with named expected delta; default-seed town bit-identical on placement fields |

## Proof bar (this lane done = all of)

1. **Static:** tripwire green — tail slice (marker-anchored, inside
   `buildWorld`) contains 0 `rnd(`; the four tail callees' bodies contain
   0 `rnd(`; exactly one `seedStateFinal` write, before `return`; no
   `seedState` write outside the `rnd()` definition; no `__rsw` seed setter.
2. **Runtime ×2 (valid loads only, `rectsSource='loaded'`, equal `bGridN`):**
   `seedStateFinal == seedAfterFrontage` in both, and
   `seedAfterFrontage == LCG^pass(seedBeforeFrontage)` with `pass` recomputed
   from that run's census (491 at audit baseline — never hardcoded).
3. **Negative control (implementer, scratch copy):** insert one `rnd()` in
   the tail → tripwire fails **and** driver delta reads 1 → revert → green.
   Both guards must fire; either alone is insufficient (R6).
4. **Post-return isolation:** after `trafficStats`/`pedestrians` appear,
   `seedStateFinal` unchanged; `Math.random` occurrence count in `game.js`
   still 23 (AI swap is SWARM2's lane, not this one's).
5. **Invalid-run handling:** rects timeout/fetch-error load discarded by
   driver gate, never compared (carry-over, seedstate lane proof 3).

> Skipped: browser runs, all code edits (brief: cloud/light). Verified this
> pass: HEAD `52dbde2` + `M web/game.js` (batch4, zero added draw lines in
> diff); executed counts — `rnd(` 11 incl. def / 10 sites all in `buildWorld`,
> `seedState` reads only `:3802/:3832`, tail callees 0 draws (body scans),
> frontage 491-draw LCG identity reproduces baseline exactly, traffic 44 /
> ped 29 init-draw formulas from `TRAFFIC_N=12`/`PED_N=8` branches.
> Pre-frontage tree/sign town-wide totals not replayed (formulas §B are the
> contract). Risk the implementer must know: **the file is being edited
> concurrently — re-grep the marker strings at land time; if the tail has
> grown a draw by then, the tripwire (not this doc's line numbers) is the
> authority.**
