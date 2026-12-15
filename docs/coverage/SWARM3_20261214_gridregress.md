# SWARM3 2026-12-14 — `Grid.addBB` placement-semantics regression audit

Scope: junction `rogersville-world` only, game HEAD `726782d` (verified
`git rev-parse --short HEAD` = `726782d` this pass). `web/game.js` read-only
(cloud/light lane: no code edits, no browser). Question under audit: the
spatialconsumer spec (`SWARM3_20261214_spatialconsumer.md` §3.1) adds
multi-cell insertion `addBB(bb, item)` to the `Grid` class (cell 28) for a
runtime collision index. **Constraint: that must not change placement-loop
query results** — the same class backs the build-time guards in `buildWorld`
(`game.js:3419` area) that place the generated town (spawn/downtown,
starter extras, trees, road-side classification).

Inputs: `SWARM3_20261214_spatialconsumer.md`,
`SWARM3_20261214_spatialindex.md`, `SWARM3_20261214_frontguard.md`,
`SWARM3_20261214_guardcensus.md` (known centre-cell false-pass, R2 there).
At HEAD `726782d` shipped code has **no** `addBB`, no `collGrid`, no
`collVersion` (grep `addBB|collVersion|collGrid` in `web/game.js`: 0 hits;
`pushOut` still linear at `:3819`). This audit is of the *proposed* change.

## Verdict: **SAFE ONLY AS CLASS-ADDITIVE + SEPARATE INDEX — UNSAFE ON THE SHARED `bGrid` INSTANCE**

- Adding an `addBB` method to `class Grid` (`:2634-2654`) while leaving
  `add` (`:2637-2642`) and `forNear` (`:2643-2653`) byte-unchanged, and
  putting multi-cell entries only in a **new, separate** `collGrid`
  instance (spatialconsumer §3.2), changes **zero** placement-loop
  results: `bGrid`/`rGrid` construction and every query below run exactly
  as today. `Grid` instances share no state (each owns its `cells` Map,
  `:2635`).
- Switching the **existing `bGrid` insertion** (`:3438`, centre-only) to
  `addBB`, or retaining that instance as the runtime index, is **not**
  placement-neutral — with or without consumer dedup (§3). It enlarges
  the candidate set, which (a) multiplies `findDowntown`'s count per
  building and can move the downtown/spawn anchor, and (b) turns today's
  documented centre-cell false-passes in `clearOfBuildings` into
  rejections, which also shifts the seeded `rnd()` stream for every
  later procedural placement (RNG cascade, §4 R2). That may be a
  *desirable* correctness fix, but it is a town-regeneration change, not
  a free one, and must not ride along inside the S2 collision slice.
- Recommendation: **separate index** — shared class, separate instance,
  additive method, dedup/sort in the consumer wrapper (`collCollect`),
  exactly as spatialconsumer §3.1–3.2 specifies. Do not reuse `bGrid`:
  it is local to `buildWorld`, stores bare bboxes (not town indices,
  `:3438`), and mirrors the pre-ghost-drop merged set (`:3413-3437`),
  so it cannot serve runtime `pushOut` queries regardless of insertion
  shape (spatialindex §1).

## Glossary (6)

| Term | Meaning |
|---|---|
| Centre-cell insertion | Today's `bGrid.add(centreX, centreY, bb)` (`:3438`): item lives in the one cell containing the bbox **centre**. Query delivery therefore depends on centre proximity, not footprint proximity. |
| Multi-cell (`addBB`) insertion | Proposed spatialconsumer §3.1: insert item into **every** cell its bbox `[minx,maxx]×[miny,maxy]` overlaps (cell 28). Candidate set becomes a superset of centre-cell delivery. |
| Multiplicity | Deliveries per item per query. Centre-only = ≤1. `addBB` = one per overlapped cell intersecting the query square (up to ~42 in `findDowntown`'s 80 m box, §3). Boolean/min consumers are immune; **counting consumers are not**. |
| Separate index | New `Grid(28)` instance (`collGrid`) holding multi-cell entries, distinct from build-time `bGrid`/`rGrid`. Shared class, per-instance `cells` Map, no shared mutation. |
| Placement-loop query result | The decisions downstream of `forNear`: `clearOfBuildings` booleans, `findDowntown` count/argmax (`town.spawn`), `nearestRoadPoint` minima, and — via skipped `rnd()` draws — all later generated placements. |
| RNG cascade | `rnd()` (`:2627-2631`, LCG seeded `seedState=1`, never reset) is consumed *after* guards at tree sites. One extra rejection skips post-guard draws, shifting sizes/kinds/offsets for all subsequent procedural placements in that build. |

## 1. The class and its insertion shape today (HEAD `726782d`)

`class Grid` `web/game.js:2634-2654`: `_key(i,j) = i*73856093 + j*19349663`
(`:2636`); `add(x,y,item)` inserts into the single cell
`floor(x/cell), floor(y/cell)` (`:2637-2642`); `forNear(x,y,r,cb)` visits
every cell overlapped by the square `[x±r]×[y±r]` and calls `cb` per item
per cell — **no dedup** (`:2643-2653`). Two instances exist, both local to
`buildWorld`, both cell 28:

- `bGrid` (`:3419`): for each bbox in `gridBBs` (filtered OSM set + all
  Blender rects, `:3434-3436`; OSM-only if `rects` lost the load race),
  `bGrid.add((bb[0]+bb[1])/2, (bb[2]+bb[3])/2, bb)` — **centre-only**
  (`:3438`). Item = bare `[minx,maxx,miny,maxy]`.
- `rGrid` (`:3439`): road samples, `rGrid.add(px, py, [px, py, width])`
  every 2nd road point (`:3440-3445`). Item = a **point** `[x,y,width]`,
  not a bbox — shape matters for §4 R4.

Candidate condition today (bGrid): item delivered iff its centre's cell is
among the query square's cells — i.e. centre inside the square *expanded
to cell boundaries* (≤28 m leak/side), then the consumer's exact filter
(`bboxDist < r`) decides. Known consequence (frontguard R2, guardcensus):
a large footprint whose centre cell is outside the query cells but whose
edge is within `r` is **never tested → false pass**. This is today's
placement semantics; "fixing" it changes generated output.

`addBB` (spatialconsumer §3.1) candidate condition: delivered iff bbox
overlaps any queried cell — bbox inside the same cell-expanded square.
Superset of centre-only (centre cell ⊆ overlapped cells); nothing lost,
only gained, plus multiplicity. The finite/ordered guard in that spec
(`bb[0]<=bb[1] && bb[2]<=bb[3]`, all finite, else return 0) is
load-bearing: `town.buildingBB` can contain `[Infinity,-Infinity,…]` for
empty point lists (`:3402-3411`); centre-only `add` turns that into a
`NaN` key that never matches (harmless today), while a naive `addBB`
loop `floor(-Inf/28)..floor(Inf/28)` hangs forever.

## 2. Consumer inventory (grep-exhaustive at `726782d`)

`grep 'new Grid|forNear|clearOfBuildings|nearestRoadPoint|findDowntown|bGrid|rGrid'`
over `web/` returns only `game.js` (+ docs). No other JS file imports or
reuses this class (no exports; single-module script). `tests/` has **zero**
Grid/`forNear` hits — placement regression has no existing automated cover.

| # | Consumer | Site | Query | Multiplicity-sensitive? | Effect if entries become `addBB` on same instance |
|---|---|---|---|---|---|
| C1 | `clearOfBuildings(index,x,y,r)` — boolean guard (`:2663-2667`: `forNear` + `bboxDist(bb,x,y)<r`) | def `:2663` | r-box | **No** (boolean OR; callback short-circuits on `clear` flag for the test but still iterates) | Result can only flip pass→reject (superset candidates, exact `bboxDist` filter). Turns centre-cell false-passes into correct rejections — changes placements. |
| C1a | ↳ starter skate extras | `:3512` r=3.0 | via C1 | — | Fewer/different `ledgeProp`/`handrailProp` + `grindSpots` near large footprints; `placed>=3` cap (`:3509`) reached at later candidates. |
| C1b | ↳ roadside trees (generic loop) | `:3737` r=11 | via C1 | — | Rejected trees skip post-guard draws `s=0.85+rnd()*0.55`, `kind=rnd()` (`:3738-3742`) → **RNG cascade** over all later trees. (Pre-guard `rnd()` skip `:3734` and offset draw `:3735` already consumed.) |
| C1c | ↳ US-72 frontage trees | `:3791` r=9 | via C1 | — | Rejected trees skip scale draw `1.5+rnd()*0.7` in call arg (`:3792`) → RNG cascade. |
| C2 | `findDowntown(index,data)` — **count** (`:2860`: `forNear(p,80, bb=>{ if(bboxDist<18) count++ })`), argmax with `>` (first wins ties, `:2861`) | def `:2850`, call `:3448` | 80 m box, 18 m filter | **YES — the dangerous one** | Each bbox counted once per overlapped cell inside the box. Small rect ≈1×; 60 m rect up to ~9×; 264 m footprint clipped by box to ~42×. Bias ∝ footprint size → `bestCount` and anchor can **move** → `town.spawn`, `DOWNTOWN_R=420` set (`:3451-3452`), shopfront/street logic all shift. Comment `:2859` ("building-centre cells") is the design contract being broken. |
| C3 | `nearestRoadPoint(index,x,y,maxR)` — min (`:2670-2678`) | def `:2670` | maxR box | No (min idempotent), **but rGrid-only** | Unaffected by `bGrid.addBB`. Becomes silently wrong only if someone applies `addBB` to `rGrid` point items `[x,y,width]` (4-array bbox expected; §4 R4). |
| C3a | ↳ building class (retail/civic/garage/house) | `:3553` maxR 45 | via C3 on `rGrid` | — | `onStrip` test (`:3554`) — depends on rGrid integrity only. |
| C3b | ↳ street-side/storefront choice per facade edge | `:3619` maxR 42 | via C3 on `rGrid` | — | Chooses `street` edge; downstream glass/awning/sign/bench/grind props (`:3642-3687`). rGrid-only. |
| — | `pushOut` collision (proposed `collGrid` consumer) | today `:3819` linear; spec spatialconsumer §3.4 | Q=r+4 box | Dedup+sort in wrapper (spec) | The **intended** `addBB` consumer — separate instance, indices not bboxes, stamp-deduped. Not a placement consumer. |

Explicit non-consumers (name collisions, unaffected by a JS `addBB`):

- `web/base.js` — its own 2.0 m site grid (`BASE_GRID_M`, `:19`); piece
  validity/overlap, no `Grid` class, no `forNear`.
- `scripts/audit_map_completeness.py:94` — Python `Grid`, already
  multi-cell (`add` ranges over bbox cells, `:99-104`) **with dedup at
  query** (`candidates()` seen-set, `:106-115`). Useful precedent: dedup
  belongs in the query wrapper, not the container.
- `tools/bake_blender_ground.py` raster (3 m terrain/road grid) and
  vendored three.js `GridHelper` — unrelated.
- Blender/data pipeline (`scripts/build_world_data.py`,
  `blender_scene.py`) — placement guards there operate on data records,
  never on the JS class. (In GLB mode the procedural `trees` mesh is
  hidden anyway — frontguard §1 — but spawn anchor, `grindSpots`, and
  classification remain live in the web build.)

Lifetime note: `bGrid`/`rGrid` are `const` locals inside `buildWorld`
(`:3419/:3439`), discarded on return (`:3803`). Placement loops C1a–C3b
all run inside that scope, in order: `findDowntown` (`:3448`) → starter
extras (`:3512`) → building loop incl. C3a/C3b (`:3532+`) → trees
(`:3712`, `:3774`). Any `addBB` entries added to `bGrid` *before* those
loops are visible to them; there is no safe point inside `buildWorld`
to populate a shared instance "after placement but before runtime"
without restructuring the function — the instance dies with the scope.

## 3. Shared vs separate: what exactly changes for existing callers

Additive method, separate instance (recommended): **nothing**. `add`/
`forNear` untouched, `bGrid`/`rGrid` built and queried identically,
`collGrid` is a third instance the placement loops never see. The
spatialconsumer mandate ("must not change placement-loop query
results") is satisfied by construction, not by testing.

Shared instance (switch `:3438` to `addBB`, or retain `bGrid` for
runtime), per consumer:

- **C2 `findDowntown` — breaks by multiplicity.** Counts inflate per
  overlapped cell (R1 below); argmax/ties can flip; `town.spawn` and
  the 420 m downtown set move. Even *with* dedup added at C2, counts
  still change vs today: a large bbox with edge <18 m but centre
  >80 m/cell away was missed before, counted now (§1). Dedup fixes
  multiplicity, not candidate-set growth. Zero-change is impossible
  on a shared instance.
- **C1 `clearOfBuildings` — breaks by candidate growth (boolean).**
  Monotonic true→false only. Undeduped duplicates are harmless to
  the result (idempotent boolean) but waste iterations. This is the
  documented false-pass fix (frontguard R2) arriving as a side
  effect, with RNG cascade (R2).
- **C3 `nearestRoadPoint` — untouched** (rGrid-only), unless rGrid
  insertion is also switched, which corrupts it (R4).

Item-type mismatch alone kills instance reuse: `bGrid` stores bbox
arrays (`:3438`); a runtime index needs town **indices** for
order-preserving dedup/sort (spatialconsumer §3.2, §3.4). And
`bGrid` contents ≠ runtime arrays: pre-ghost-drop merged mirror,
rects-race dependent (`:3421`), never rebuilt on the three
array-replacement sites (spatialindex §3.4). Reuse would query the
wrong set with the wrong item type.

## 4. Top risks

1. **R1 — `findDowntown` count multiplicity moves the spawn.**
   `forNear(p,80,…)` visits ~6×6 cells; a bbox overlapping k of them
   counts k times if `bboxDist<18`. k ranges 1 (5 m rect) to ~42
   (264 m footprint clipped by the box). `bestCount`/`anchor`
   (`:2861-2863`, first-wins ties) can flip to a large-building
   street → different `town.spawn` (`:3449`), different downtown
   set, different starter extras. Silent: no error, just a
   different town. Mitigation: never share the instance; if C2 is
   ever migrated deliberately (slice M), dedup per query *and*
   snapshot-compare the anchor.
2. **R2 — RNG cascade from stricter guards.** Extra rejections at
   `:3737`/`:3791` skip post-guard `rnd()` draws (`:3738-3739`,
   `:3792`); the LCG (`:2627-2631`, seed 1 at load, never reset)
   then yields different kinds/scales for every later tree, and
   `:3512`'s `placed` cap admits different starter spots. Diff
   appears everywhere downstream of the first changed decision —
   impossible to eyeball as "one tree removed".
3. **R3 — Degenerate-bbox hang in naive `addBB`.** Empty-footprint
   BBs are `[Inf,-Inf,Inf,-Inf]` (`:3402-3411`). Centre-only `add`
   is harmless (NaN key, never matched); unguarded range loops hang
   the build. Keep spatialconsumer §3.1's finite/ordered guard
   (return 0) verbatim; prove it in the harness (P5).
4. **R4 — `addBB` applied to `rGrid` point items.** Samples are
   `[x,y,width]` (`:3443`), not `[minx,maxx,miny,maxy]`. Guarded
   `addBB` inserts nothing (NaN/non-finite or inverted) →
   `nearestRoadPoint` returns null → C3a misclassifies buildings
   (no `onStrip` retail, no civic-by-frontage) and C3b loses
   storefront streets. Silent and town-wide. Guard: `addBB` calls
   only on `collGrid` (grep proof bar).
5. **R5 — Retaining `bGrid` as the runtime index** (thermal M1
   phrasing) queries a stale, pre-merge set of bare bboxes instead
   of live `town.buildings` indices — wrong candidates, wrong
   order, no epoch rebuild. Separate `collGrid` + `collVersion`
   lazy rebuild (spatialconsumer §3.2) is the specified fix.
6. **R6 — `_key` collisions** (`:2636`, linear hash): distinct
   cells can collide → false candidates. Safe for C1/C3 (exact
   `bboxDist`/min filters) and for C2's *filter* (count requires
   real `bboxDist<18`); only perf noise today, and under
   multi-cell insertion still cannot hide a true candidate
   (inserted under every overlapped cell's key). Note, don't fix.

## 5. Regression scenarios (synthetic, cell 28)

| # | Setup | Centre-only today | Shared-instance `addBB` | Required under separate index |
|---|---|---|---|---|
| R1 | `bb=[100,180,0,20]` (centre 140,10); `clearOfBuildings(x=95,y=10,r=11)` | Centre cell (5,0) outside query cells (3,0) → not delivered → **pass** (bboxDist=5 <11: false pass) | Delivered → **reject** | Pass (unchanged); fix only in slice M |
| R2 | Two downtown candidates: street A, 10 small rects edge<18 m (count 10); street B, 3 large rects edge<18 m overlapping 6 query cells each (count 18) | A wins (10>3) | **B wins (18>10)** — spawn moves | A wins, `anchor.count` unchanged |
| R3 | Same as R2 but C2 deduped (stamp per bb) | A=10, B=3 | A=10, B=3 **plus** any large edge<18 m/centre>80 m bboxes now counted → can still flip | n/a (dedup lives in `collCollect`, not placement) |
| R4 | `rGrid.addBB([x,y,width],…)` misuse | — | Inserts 0 (guard) or wrong cells → C3a/C3b null/wrong | `addBB` call sites: `collGrid` only (grep) |
| R5 | `bb=[Infinity,-Infinity,Infinity,-Infinity]` (empty pts, `:3403`) | `add(NaN,NaN)` → dead key, harmless | Unguarded: infinite loop. Guarded (spec §3.1): return 0 | Return 0, build completes |
| R6 | First generic tree station rejected only under `addBB` | `s`,`kind` drawn (`:3738-3739`) | Draws skipped → all later tree kinds/scales shift | Decision log + end-of-`buildWorld` `seedState` identical to HEAD |

## 6. Slices

| Slice | Content | Placement effect |
|---|---|---|
| **S (recommended, = spatialconsumer S2a scope)** | Add `addBB` to class (guarded, §3.1 there); new `collGrid=new Grid(28)` built from live `town.buildings`/`buildingBB` indices; `collCollect` dedup+sort wrapper; `bGrid`/`rGrid` lines `:3419-3445` **byte-untouched**; `?coll=` default `linear` | **Zero by construction.** This audit's proof bar below is the acceptance check. |
| **M (deliberate semantics fix, separate PR)** | Switch `bGrid` insertion to `addBB`; dedup `findDowntown` per query (stamp by bbox identity); accept stricter C1 (true >11 m/>9 m/>3 m footprint guards per AGENTS.md) | Town regenerates: anchor may move (exact-detup counts, R3), fewer trees near large footprints, RNG cascade. Needs visual snapshot diff + frontguard census update. Do **not** fold into S. |
| **L (optional convergence)** | After M proven: single retained index built once from final arrays serving both placement (deduped queries) and `pushOut`; retire centre-only path. Requires final-arrays ordering vs placement-loop ordering restructure (`bGrid` built `:3419` before merge completes) | Same town as M by construction; only safe as a refactor *after* M's snapshot exists. |

Slicing rule: S must land with placement proof green before any
default flip to `grid`; M is gated on its own snapshot, never on
S2's pushOut parity (different claim).

## 7. Proof bar (binding for slice S)

1. **Static:** diff shows `add`/`forNear`/`bGrid`/`rGrid` construction
   (`:2637-2653`, `:3419-3445`) unchanged; `grep -n 'addBB' web/game.js`
   hits only the method + `collGrid` build; `grep -n 'new Grid'`
   returns exactly `bGrid`, `rGrid`, `collGrid`.
2. **Synthetic harness** (Node, throwaway, no browser needed):
   transcribe `Grid` + specs (§5 R1–R6): centre-only vs `addBB`
   candidate sets (superset, dedup+`bboxDist` = exact predicate),
   C2 multiplicity demonstration (R2 numbers), degenerate-bb
   return-0/no-hang, rGrid-shape misuse returns 0. Transcription
   evidence only.
3. **In-game placement snapshot (the binding check):** probe at end
   of `buildWorld` (proposed, not in lane): `town.spawn`
   `{x,y,h,count}`, `grindSpots` list, counts of accepted stations
   at `:3512/:3737/:3791`, and `seedState`. HEAD vs S2a must be
   **identical** (same rects-loaded branch both runs). Any diff =
   shared-instance leak, block.
4. **Carried gates (not re-litigated):** spatialconsumer §5 ≥10⁶
   pushOut dual-run parity for the collision claim; collepoch
   E1–E10 for epoch accounting; thermal phone soak before any
   default flip. Placement snapshot is desktop evidence; it proves
   *no-change*, never phone perf.

---
Skipped: no code applied, no browser/device run (lane), no
`buildWorld` execution. Risk the owner must know: the centre-cell
false-pass (R1/frontguard R2) is real today — slice M fixes it,
but until then trees can sit within 11 m of a large footprint's
edge; S deliberately preserves that behaviour to keep the
collision slice placement-neutral.


...[truncated 10486 chars]