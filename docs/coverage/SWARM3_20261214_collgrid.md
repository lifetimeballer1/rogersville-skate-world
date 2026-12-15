# SWARM3 2026-12-14 — Separate `collGrid` implementation spec (diff-ready, NOT applied)

Scope: junction `rogersville-world` only, game HEAD `726782d` (verified this
pass: `git rev-parse --short HEAD` = `726782d`,
`726782d9a734a597b7b73607b2a7d6f44e28b7a4`). `web/game.js` read-only
(cloud/light lane: no code edits, no browser). This is the **index half** of
the spatialconsumer S2 spec (`SWARM3_20261214_spatialconsumer.md` §3.1–3.2),
pinned at current HEAD with the gridregress constraint
(`SWARM3_20261214_gridregress.md`) as the binding safety condition, and the
collepoch S1 contract (`SWARM3_20261214_collepoch.md`) as its precondition.
**Diff snippets are design only — NOT applied.** At HEAD shipped code has no
`addBB`, no `collGrid`, no `collVersion` (grep over `web/`: 0 hits;
`pushOut` still linear at `web/game.js:3819`).

## Verdict: **SAFE ONLY AS CLASS-ADDITIVE + SEPARATE INDEX — `new Grid(28)` instance, never the shared `bGrid`**

- Add `addBB` to `class Grid` (`:2634-2654`) leaving `add` (`:2637-2642`)
  and `forNear` (`:2643-2653`) byte-unchanged, and build multi-cell entries
  only in a new module-level `collGrid = new Grid(28)` fed from the **live**
  `town.buildings`/`town.buildingBB` pair (indices, not bboxes), consumed
  through a stamp-dedup wrapper (`collCollect`). Instances share no state
  (each owns its `cells` Map, `:2635`), so placement queries cannot see the
  new entries: zero placement change **by construction**, not by testing.
- Reusing `bGrid` (centre-only insertion `:3438`, bare-bbox items, local to
  `buildWorld :3356-3804`, pre-ghost-drop merged mirror `:3413-3438`) for
  runtime queries, or switching its insertion to `addBB`, is **unsafe as a
  ride-along**: `findDowntown` counts deliveries (multiplicity up to ~42×,
  §1 C2) and can move `town.spawn`; `clearOfBuildings` flips pass→reject
  (centre-cell false-passes become rejections) and the seeded `rnd()` stream
  cascades (§1 C1). That correctness fix is a separate town-regeneration
  slice (gridregress slice M), never part of S2.
- `collVersion` consumption is one lazy check at the head of `pushOutGrid`
  (`collBuiltVersion !== collVersion → buildCollIndex()`); the index spec
  adds **no** bump sites. Slice order is binding: **S1 epoch first, alone**
  → S2a (`collGrid` + dual-run, default `linear`) → parity + placement
  proof → S2b default flip → soak → S2c cleanup (§4).

## Glossary (6)

| Term | Meaning |
|---|---|
| Separate index (`collGrid`) | New module-level `Grid(28)` holding multi-cell entries keyed by town **index**; distinct instance from build-time `bGrid`/`rGrid`, same class, no shared `cells` Map. |
| Multi-cell insertion (`addBB`) | Proposed §2.2: insert item into **every** cell its bbox `[minx,maxx]×[miny,maxy]` overlaps (cell 28). Candidate set is a superset of centre-only delivery. |
| Multiplicity | Deliveries per item per query cell. Centre-only = ≤1; `addBB` = one per overlapped queried cell. Boolean/min consumers are immune; counting consumers are not — hence dedup (§2.3) and no shared instance (§1). |
| Dedup nonce (`collCollect`) | Per-`pushOut`-call stamp (`collStamp`/`collNonce`) + `id > afterId` cursor in the consumer wrapper: each building index queued **once per call**, ascending after sort — drift order preserved for `pushOutGrid`. |
| Epoch consumption | S2 reads S1's `collVersion` exactly once per grid call (`!== collBuiltVersion` ⇒ rebuild, then adopt). Equality = arrays unchanged at every S1 bump site (§1.3). |
| Placement snapshot | Read-only fingerprint of `buildWorld` output (spawn, `grindSpots`, end-of-build `seedState`, pre-merge lengths, rects branch) compared byte-identical HEAD-baseline vs candidate (§5). Any diff = shared-instance leak. |

## 1. Consumer audit (`726782d`, grep-exhaustive)

Grep `new Grid|forNear|clearOfBuildings|nearestRoadPoint|findDowntown|bGrid|rGrid|pushOut|town\.buildings`
over `web/game.js`. No other JS file uses this `Grid` class (no exports);
`tests/` has zero Grid hits (placement regression has no automated cover).

### 1.1 Placement consumers of `bGrid`/`rGrid` (must stay byte-untouched)

Class: `Grid` `:2634-2654` (`_key :2636`, `add :2637-2642`, `forNear :2643-2653`,
no dedup). `bGrid = new Grid(28)` `:3419`, centre-only fill
`bGrid.add((bb[0]+bb[1])/2, (bb[2]+bb[3])/2, bb)` `:3438` over `gridBBs`
(filtered OSM + Blender rects `:3434-3436`, OSM-only if rects lost the race).
`rGrid = new Grid(28)` `:3439`, point items `[x,y,width]` `:3443`.

| # | Consumer | Site | Sensitive? | Effect if `bGrid` entries became multi-cell |
|---|---|---|---|---|
| C1 | `clearOfBuildings(index,x,y,r)` `:2663-2667` (`bboxDist < r` boolean) | starter extras `:3512` r=3.0; generic trees `:3737` r=11; US-72 frontage trees `:3791` r=9 | Boolean: flips pass→reject only (superset candidates) | Centre-cell false-passes (large footprint edge < r, centre cell outside query) become rejections → fewer/different starter spots (`placed>=3` cap `:3509`) and trees; skipped post-guard `rnd()` draws (`:3738-3739`, `:3792`; LCG `:2627-2631`, seed 1, never reset) **cascade** over all later placements |
| C2 | `findDowntown(index,data)` `:2850-2872`: `forNear(p,80, … bboxDist<18 → count++)` `:2860`, first-wins argmax `>` `:2861`; call `:3448` → `town.spawn :3449` | **YES — the dangerous one** | Each bbox counted once per overlapped cell in the 80 m box: 5 m rect ≈1×, 60 m rect ~9×, 264 m footprint clipped ~**42×**. Bias ∝ footprint size → `bestCount`/anchor can move → spawn, `DOWNTOWN_R=420` set (`:3451-3452`), shopfront logic shift. Dedup alone does not restore HEAD counts (candidate set also grows) |
| C3 | `nearestRoadPoint(index,x,y,maxR)` `:2670-2678` (min, idempotent) on **`rGrid` only** | building class `:3553` maxR 45; facade street choice `:3619` maxR 42 | No (min) — unless `addBB` is misapplied to `rGrid` point items `[x,y,width]` (§3 R4): guarded `addBB` inserts 0 → null → misclassification/storefront loss town-wide |

Lifetime: `bGrid`/`rGrid` are `const` locals of `buildWorld`
(`:3419`/`:3439`), discarded at `return {cx, cy}` (`:3803`). There is no
safe in-scope point to populate `bGrid` "after placement, before runtime"
without restructuring — one more reason the runtime index is a separate
module-level instance built lazily from live arrays.

### 1.2 Runtime consumer (`pushOutGrid`, spatialconsumer S2)

`pushOut(x,y,r)` `:3819-3848`: ascending scan (`:3821`), drifted point
(`:3823`), bbox reject (`:3824`), `pointInPoly` (`:3826`) + per-edge `hypot`;
hits **accumulate** into `dx,dy` (`:3843-3844`) — processing order is
load-bearing. Callers: player `:6376` (r `:6372`, ×3 offsets `:6373`),
Hollow spawn `:6823` (r 0.5), Hollow chase `:6868` (r 0.45), probe exposure
`:2437`. The indexed path reuses the per-building body (`:3825-3845`)
verbatim, candidates ascending, extension re-query on covered-box exit
(spatialconsumer §3.4 — not re-specified here; this doc pins its index).
Non-consumers unchanged: `pushOutExtra` `:3853-3889` (tiny
`extraColliders :2426` list), traffic/peds (0 `pushOut` calls).

### 1.3 Mutation sites S1 owns (`collGrid` adds no bumps)

| Site | Lines at `726782d` | S1 bump (collepoch §2.2) |
|---|---|---|
| A `buildWorld` initial fill | `town.buildings` `:3401`, `town.buildingBB` map `:3402-3411` | after `:3411`, once |
| B `mergeBlenderCollision(rects)` (def `:2260`) | replace `:2325-2326`, rect pushes `:2327-2330` | after `:2330`, once |
| C `rebuildBaseColliders()` (def `:4537`; early return `:4538` = no bump) | strip assign `:4545-4546`, tail pushes `:4560-4561`, publish `:4571` | at `:4571`, once per completed call |

These are the **only** `town.buildings/buildingBB` write sites (grep:
reads elsewhere only). Boot order now: `buildWorld` call `:7020` →
`initSurvival :7029` → `initBase :7030` → `mergeBlenderCollision :7032`;
lazy first-build absorbs ordering. Degenerate BBs `[Infinity,-Infinity,…]`
from empty pts (`:3402-3411`) exist in the live arrays — §2.2's guard is
load-bearing against them.

## 2. Spec (diff-ready; anchors at `726782d` — grep anchors authoritative)

### 2.1 Precondition S1 (lands first, alone — do not redeclare here)

```js
// --- S1 (collepoch §2.1): after town literal :2420, beside extraColliders :2426 ---
let collVersion = 0, collBuiltVersion = -1;   // built=-1 ⇒ dirty until first build
let collRebuilds = 0;
window.__rsw.collState = () => ({ collVersion, collBuiltVersion,
  dirty: collBuiltVersion !== collVersion, rebuilds: collRebuilds,
  buildings: town.buildings.length, tail: baseTailPolys.length });
```
Plus the three `collVersion++` bumps (§1.3). If S1 lands under different
names, adapt references — never a second counter.

### 2.2 `Grid.addBB` — additive method only (after `add`, `:2642`)

```js
// --- spec only: inside class Grid, after add() (:2637-2642); add/forNear unchanged ---
addBB(bb, item) { // insert item into every cell bb overlaps; returns cells touched
  if (!(bb[0] <= bb[1] && bb[2] <= bb[3]) || !Number.isFinite(bb[0] + bb[1] + bb[2] + bb[3])) return 0;
  const c = this.cell;
  const i0 = Math.floor(bb[0] / c), i1 = Math.floor(bb[1] / c);
  const j0 = Math.floor(bb[2] / c), j1 = Math.floor(bb[3] / c);
  let n = 0;
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
    const k = this._key(i, j);
    let a = this.cells.get(k);
    if (!a) { a = []; this.cells.set(k, a); }
    a.push(item); n++;
  }
  return n;
}
```
Finite/ordered guard is mandatory: unguarded, an `[Inf,-Inf,…]` BB loops
forever (`floor(Inf/28)..floor(-Inf/28)`), while centre-only `add` is
harmless (NaN key, never matched). `_key` collisions (`:2636`) only add
false candidates the `:3824` bbox reject filters; never hide a true one.

### 2.3 `collGrid` state, builder, dedup wrapper (module level, outside `buildWorld`)

Placed in the collision section after `pointInPoly` (`:3808-3816`), before
the `pushOut` comment (`:3818`) — textually **outside** `buildWorld`
(`:3356-3804`), which is the structural half of the untouched proof (§2.5):

```js
// --- spec only: module state + lazy builder (consumes S1 collVersion; spatialconsumer §3.2) ---
let collGrid = null, collEntries = 0;
let collStamp = new Int32Array(0), collNonce = 0;
let collCand = [];                       // scratch; pushOutGrid is non-reentrant (pin: no re-entry via forNear cb)
let collStats = { calls: 0, bboxTests: 0, extensions: 0, lastCand: 0, maxCand: 0 };
function buildCollIndex() {
  collGrid = new Grid(28);               // <-- the ONLY new Grid instance; cell 28 matches bGrid/rGrid
  collEntries = 0;
  for (let i = 0; i < town.buildings.length; i++)
    collEntries += collGrid.addBB(town.buildingBB[i], i);   // live pair, town INDEX as item
  if (collStamp.length < town.buildings.length)
    collStamp = new Int32Array(town.buildings.length);
  collBuiltVersion = collVersion;        // adopt epoch ONLY after the build completes
  collRebuilds++;
}
function collCollect(cx, cy, Q, afterId, nonce, out) {   // the only query API the consumer needs
  collGrid.forNear(cx, cy, Q, id => {
    if (id > afterId && collStamp[id] !== nonce) { collStamp[id] = nonce; out.push(id); }
  });
}
```
Insertion contract: item = town index `i` (never the bbox array — runtime
dedup/sort and the `:3825` pair lookup need the index; `bGrid`'s bare bboxes
cannot serve). One nonce per `pushOut` call (not per extension re-query), so
extension merges dedup against still-queued ids; `id > afterId` additionally
excludes processed ids. Expected `collEntries` ≈7.7k for ~3,665 buildings
(spatialindex §3.1) — probe-printed, >10× buildings ⇒ investigate, never ship
blind. Rebuild spike (~7.7k inserts) lands on the mutation tick only.

### 2.4 Consumption in `pushOutGrid` (head check + dispatcher; body per spatialconsumer §3.4)

```js
// --- spec only: head of pushOutGrid (placed beside pushOutLinear, ex-pushOut :3819) ---
function pushOutGrid(x, y, r) {
  if (collBuiltVersion !== collVersion) buildCollIndex();   // <-- the epoch consumption (only read)
  collStats.calls++;
  if (collNonce >= 2147483647) { collStamp.fill(0); collNonce = 0; }
  // … covered-box / drift loop verbatim per spatialconsumer §3.4, using collCollect + sort …
}
```
Dispatcher keeps the public name/callers (`:2437, :6376, :6823, :6868`
unchanged): rename current `pushOut` body to `pushOutLinear` (byte-identical
except name), add `?coll=linear|grid|dual` (default **`linear`** in S2a;
precedent `URLSearchParams` — grep anchor), dual-run asserts strict
`[dx,dy,hit]` equality and records first mismatch. **S2 adds no bump sites.**
Probe companion beside S1's `collState()` (initBase block, anchor
`__rsw.rebuildBaseColliders :5287`): `collIndexState()` returning
`{mode, version, builtVersion, entries, buildings, stats, mismatches}`.

### 2.5 `buildWorld` untouched proof (static, binding for S2a)

| Check | Pass condition |
|---|---|
| Hunk scope | `git diff web/game.js` touches **no** line in `:2637-2653` (`add`/`forNear`) or `:3419-3445` (`bGrid`/`rGrid` construction + fills). `addBB` is inserted after `:2642`; index state sits after `:3816` — both outside those ranges |
| `grep -n 'addBB' web/game.js` | Exactly 2 sites: the method definition + the `buildCollIndex` call (`collGrid.addBB(…, i)`). Any hit on `bGrid`/`rGrid` = block |
| `grep -n 'new Grid' web/game.js` | Exactly 3: `:3419` `bGrid`, `:3439` `rGrid`, `buildCollIndex` `collGrid` |
| Scope | `collGrid`/`buildCollIndex`/`collCollect` declared at module level in the collision section (`:3806` header), **not** inside `buildWorld` (`:3356-3804`); placement loops C1–C3 physically cannot reference them |
| Semantics | Placement consumers C1/C2/C3 (§1.1) receive the identical instance contents as HEAD: same cells, same items, same delivery order — hence identical booleans, counts, minima, and `rnd()` draw sequence by construction |

## 3. Top risks

1. **Dedup omission = double-applied pushes.** Multi-cell delivery repeats an
   index per queried cell; without `collCollect`'s nonce stamp, `pushOutGrid`
   would test (and accumulate `dx,dy` from) one building several times —
   silently wrong physics, no error. Mitigation: §2.3 wrapper is the only
   query API; ascending sort after collect; §5 strict dual-run parity.
2. **Shared-`bGrid` counting ×42 (C2).** Switching `:3438` to `addBB` (or
   retaining `bGrid` as the index) inflates `findDowntown` counts ∝ footprint
   area (≤~42× in the 80 m box `:2860`) and can move `town.spawn`
   (`:3449`) — a different town with no crash. Mitigation: §2.5 grep proof;
   deliberate-migration slice M only, with dedup **and** anchor snapshot.
3. **Boolean flips → RNG cascade (C1).** Superset candidates turn centre-cell
   false-passes into rejections at `:3512/:3737/:3791`; each flip skips
   post-guard `rnd()` draws (`:3738-3739`, `:3792`) and shifts every later
   tree kind/scale. Looks like noise everywhere downstream. Mitigation:
   separate instance (by construction) + §5 placement snapshot identity.
4. **Stale index via missed bump / early adoption.** Any
   `town.buildings/buildingBB` write outside A/B/C (§1.3), or adopting
   `collBuiltVersion` before the insert loop finishes (partial set cached as
   valid after a mid-build throw), leaves `built === version` over changed
   arrays — undetectable inside `pushOut`. Mitigation: §1.3 grep contract,
   adopt-after-build (§2.3), collepoch E1–E10 carried (§5).
5. **Degenerate-bbox hang.** `[Inf,-Inf,Inf,-Inf]` BBs (`:3402-3411`) in a
   naive `addBB` range loop hang the build. Mitigation: §2.2 finite/ordered
   guard verbatim (return 0); harness case R5 (gridregress §5).
6. **`addBB` misapplied to `rGrid` point items.** Samples are `[x,y,width]`
   (`:3443`); guarded `addBB` inserts 0 → `nearestRoadPoint` null → C3a
   misclassification + C3b storefront loss, silent town-wide. Mitigation:
   §2.5 grep (addBB call sites: `collGrid` only). Minor, noted not fixed:
   `_key` collisions (`:2636`) add false candidates only — exact filters
   downstream decide; `collCand` scratch assumes non-reentrancy (pinned §2.3).

## 4. Slice order (epoch S1 first — binding)

| Slice | Content | Behaviour change |
|---|---|---|
| **S1** | §2.1 state + 3 bumps (A `:3411`, B `:2330`, C `:4571`) + `collState()` probe (collepoch §2) | None observable |
| **S2a** | §2.2–2.4: `addBB`, `collGrid` state/build/collect, `pushOutLinear` rename, `pushOutGrid`, `?coll=` default **`linear`**, `collIndexState()` probe | None by default; `?coll=grid\|dual` opt-in. Placement proof (§2.5 + §5) must be green here |
| Gate | §5 proof bar, all binding | — |
| S2b | One-line default flip `'linear'` → `'grid'` | Indexed path live; `?coll=linear` fallback kept |
| S2c | After one phone soak: delete linear path + dual dispatch | Cleanup only |
| M (separate, later) | Deliberate `bGrid` centre-cell fix: multi-cell insertion + per-query dedup in C1/C2, snapshot-diffed town regeneration (gridregress slice M) | Town changes intentionally — **never fold into S2a/S2b** |

## 5. Proof bar (binding; all three legs must pass)

**Leg 1 — Static (§2.5):** diff/grep table green; `add`/`forNear` and
`:3419-3445` byte-unchanged.

**Leg 2 — Placement snapshot identical (the no-regression claim).** Read-only
stash placed immediately before `return {cx, cy}` (`:3803`), used identically
in a HEAD-baseline run (throwaway) and the S1+S2a candidate run — stash only
*reads* locals, calls no `rnd()`/`forNear`, mutates nothing:

```js
// --- proof-only stash (spec): inside buildWorld, just before return :3803 ---
window.__rsw.placementSnapshot = JSON.stringify({
  rectsN: rects ? rects.length : null,                    // same rects branch both runs, else redo
  spawn: town.spawn, gridBBsN: gridBBs.length,
  buildingsPreMerge: town.buildings.length, buildingBBPreMerge: town.buildingBB.length,
  grindSpots: grindSpots.map(s => [s.x, s.y, s.ang, s.len, s.lift]),
  seedState });                                           // fingerprint of every rnd() draw taken
```
(`grindSpots` is live-exposed at `:5381`, `town` at `:2437`; `seedState`
`:2627` is not — hence the in-scope stash.) **Pass = byte-identical strings.**
`seedState` equality alone proves the full draw sequence (any flipped guard
decision at `:3512/:3737/:3791` skips/adds a draw); spawn + `grindSpots`
prove anchor/extras decisions. Any diff = shared-instance leak → block S2a.
Require the rects-loaded branch (`rectsN=2439`, `gridBBsN=3665` per rectsgate
lane) — an OSM-only run proves a different town.

**Leg 3 — Parity + epoch (the collision claim, carried not re-litigated):**
spatialconsumer §5 dual-run sweep — ≥10⁶ points, strict `[dx,dy,hit] ===`,
P2 inside-footprint seeds with `extensions > 0` (covered-box backstop incl.
exhaustion branch), mutation half clean (`collVersion` delta ≥1,
`collRebuilds` delta exactly 1, `built === version` at end), candidates/call
p99 ≤ 20; collepoch E1–E10 epoch accounting (delta exactly 1 per A/B/C).
Phone soak (10-min iOS Safari, minute-10 fps ≥ 80% minute-1) gates S2b→S2c
only. Desktop/sweep/snapshot evidence proves *no-change + parity*, never
phone performance.

---
Skipped: no code applied, no browser/device run (lane); `pushOutGrid` loop
body not re-specified (spatialconsumer §3.4 is the binding text; anchors
drifted +17 lines since its `93fc92e` base). Risk the owner must know: the
centre-cell false-pass (§1 C1) is real today — slice M fixes it, but until
then trees can sit within 11 m of a large footprint's edge; S2a deliberately
preserves that behaviour to keep the collision slice placement-neutral, and
flipping the default (S2b) before Legs 2–3 are green converts a dormant bug
into live physics drift.
