# SWARM3 2026-12-14 — `collVersion` epoch implementation spec

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified
`git rev-parse --short HEAD` = `93fc92e` this pass). `web/game.js` +
`web/base.js` targeted, read-only (cloud/light lane: no code edits, no
browser). Inputs: `SWARM3_20261214_spatialindex.md` §3.4 (bumps at 3 sites),
`SWARM3_20261214_rebuildtrig.md` R4/§5-M (guard must key on epoch+hp),
`SWARM3_20261214_enclshadow.md` §2.5 (enclosure signature, hook at `:4554`).
**Diff snippets are design only — NOT applied.** No `collVersion`, spatial
collider index, rebuild guard, or enclosure cache exists in shipped code
today (grep `collVersion` in `web/game.js`: 0 hits).

## Verdict: **IMPLEMENT EPOCH FIRST, ALONE — then index, then guard, enclosure last**

The epoch is trivially cheap (one `let` + three `++`) and zero-behaviour-change
on its own, but it is the load-bearing precondition for both queued consumers:
without it, a signature-guarded `rebuildBaseColliders` skip converts today's
*transient* wholesale-replacement tail-drop (self-heals on next rebuild) into
a *permanent* one (R4a), and a lazily-built spatial index cannot know when to
rebuild. Order is binding: **S1 epoch bumps + probe → S2 spatial-index
consumer → S3 rebuild guard (`epoch|site|serialize{hp}|gates`) → S4 enclosure
signature prefix (queued behind S3)**. Do not land the enclosure signature or
the rebuild skip-guard first, even though enclosure-from-pieces is geometrically
epoch-independent today (§3.2) — the queued enclosure must share the single
invalidation source so probe/enclosure and colliders can never disagree.

## Glossary (6)

| Term | Meaning |
|---|---|
| Epoch (`collVersion`) | Monotonic counter bumped exactly once per completed logical replacement of the `town.buildings`/`town.buildingBB` pair; value equality = arrays unchanged |
| Built version | `collBuiltVersion`: epoch at which the spatial index was last built; `!== collVersion` ⇒ index dirty |
| Replacement site | One of the 3 places that assigns/pushes the collider pair (§1); the only sites allowed to bump |
| Base tail | ≤64 piece footprints appended by `rebuildBaseColliders` (`game.js:4543-4545`), excludes walk-through (`:4474`), rubble `hp≤0` (`:4538`), open gates (`:4539`) |
| Guard key | Skip condition for S3/S4: `collVersion \| site.id \| JSON(serialize()) \| JSON(gateOpenBySite[site.id])` — `serialize()` includes `hp` (`base.js:416`) |
| Stale collider | Index/guard state claims arrays/pieces as-is while tail is missing (walk-through wall), present-but-rubble (invisible wall), or pieces changed raw (§4) |

## 1. Replacement-site audit (HEAD `93fc92e`, grep-exhaustive)

Grep `town\.buildings\s*=|town\.buildingBB\s*=|\.push` over `web/game.js`
returns **only** these sites (plus reads at `:3804,:4522,:6605,:6873`):

| # | Site | Lines | What changes | Bump point (spec) |
|---|---|---|---|---|
| A | `buildWorld` initial fill | `game.js:3384-3394` (`town.buildings = buildings.map(rec=>rec.pts)` `:3384`; `town.buildingBB = town.buildings.map(...)` `:3385-3394`) | Wholesale install of static OSM colliders at boot fetch (`buildWorld` called `:6969`) | **After `:3394`** (BB map closes), once for the pair — not after `:3384` alone |
| B | `mergeBlenderCollision(rects)` (def `:2255`) | `game.js:2320-2325` (`town.buildings = keptPts` `:2320`, `town.buildingBB = keptBB` `:2321`, rect pushes `:2323-2324` inside `rects.forEach` ending `:2325`) | Wholesale replace (ghost-drop filter) + append every Blender rect; **drops any base tail** (orphans `baseTailPolys` refs) | **After `:2325`** (forEach closes = function end), once |
| C | `rebuildBaseColliders()` (def `:4520-4556`) | Strip assign `:4528-4529` (conditional, only if `baseTailPolys.length` `:4522`), tail pushes `:4543-4544`, `baseTailPolys.push` `:4545` | Re-derive tail from `base.listPieces()`; replaces arrays only when stripping, else pushes onto existing arrays | **At `:4554`** (with `__rsw.baseColliders` publication), after strip+rescan+prune (`:4547-4553`) complete, once per call that reaches it |

Notes that pin the bump points:

- **One bump per logical replacement, never per array.** `buildings`+`buildingBB`
  are a paired invariant (`pushOut` indexes both by `b`, `:3804-3805`); bumping
  after `:3384` but before `:3385` would publish a half-installed pair.
- **Bump at end, not at first assignment.** If install throws mid-way (B after
  `:2320`, before rect pushes), an early bump + lazy index build would cache the
  partial set as valid (`builtVersion === collVersion`). End-bump means a throw
  leaves epoch unchanged *and* the audit (§3.3) flags the length mismatch.
- **C early return does not bump:** `if (!base || !base.isLoaded()) return;`
  (`:4521`) mutates nothing, so epoch correctly stays. A C call that strips
  nothing (empty tail) but pushes tails still bumps at `:4554`.
- **Boot-order quirk preserved, now observable:** `buildWorld :6969` →
  `initBase :6979` → `mergeBlenderCollision :6981` → async
  `base.ready.then` rebuild `:5282`. Pre-merge tail (if any) is dropped by B
  until `:5282` re-appends — unchanged semantics; epoch makes the window
  measurable (`collState()` between `:6981` and `:5282`: built < version).

## 2. Epoch spec (S1 — bumps only, no consumers)

### 2.1 Placement

Module state immediately after the `town` literal (`game.js:2403`,
`const town = { roads: [], water: [], buildings: [], buildingBB: [], spawn: null }`),
beside `extraColliders` (`:2409`). All three bump sites execute after top-level
init in normal boot (`:6969/:6981/:5282`), so no TDZ hazard; sites A/B are
function declarations anyway (`mergeBlenderCollision :2255`).

```js
// --- spec only: web/game.js after :2403 (town literal) ---
let collVersion = 0, collBuiltVersion = -1;   // built=-1 ⇒ dirty until first build
let collRebuilds = 0;                          // index builds (S2 counter, harmless in S1)
let lastCollSig = '';                          // S3 guard store; unused until S3
```

Not `town.collVersion`: the epoch must not ride the data object (serialised/
handed to probes at `:2420` as-is); a module `let` + accessor (§3.3) keeps
ownership explicit. Not per-site locals: one counter, three writers, many readers.

### 2.2 Bump statements (exact)

```js
// A: after :3394  (end of town.buildingBB map in buildWorld)
collVersion++;

// B: after :2325  (end of rects.forEach / mergeBlenderCollision)
collVersion++;

// C: at :4554, replacing/augmenting the probe line, after prune :4547-4553
collVersion++;
```

Exactly one per site per invocation (fixture E8 asserts delta=1). Even an
idempotent C call (exit-build double rebuild, `rebuildtrig` §1 trigger 12)
bumps — one wasted index rebuild at S2, never incorrectness; S3's guard is what
later suppresses the work, and it suppresses *after* seeing the new epoch (§3.2).

## 3. Consumers

### 3.1 Spatial index rebuild (S2, first real consumer)

Per `spatialindex.md` §3.4/§3.5: lazy check at head of `pushOut` (`:3802`):
`if (collBuiltVersion !== collVersion) buildCollIndex();` where the builder
iterates the pair (`town.buildings[i]`/`town.buildingBB[i]`, `:3804-3805`)
into a `Grid(28)` (`:2617`) with range insertion. Epoch alone is a sufficient
key here *because* §1 is grep-exhaustive: any content change bumps, and every
bump precedes any consumer read in the same stack (all mutations synchronous,
`rebuildtrig` §1). Length or array-identity keys would be wrong: B/C can swap
contents at equal length, and tail pushes mutate the same array reference.
Other readers need no epoch: camera clamp (`:6605`) iterates `buildingBB` live
per frame; raid/player callers (`:6347,:6774,:6819`) inherit via `pushOut`.

### 3.2 Rebuild guard + enclosure signature (S3, then S4 — queued behind epoch)

Both guards share one key; neither ships before S1+S2 proof (§5):

```js
// --- spec only: inside rebuildBaseColliders, after prune (:4553), at :4554 ---
const sig = collVersion + '|' + site.id + '|' + JSON.stringify(base.serialize())
  + '|' + JSON.stringify(gateOpenBySite[site.id] || {});
```

- **`collVersion` component (R4a):** wholesale replacement (A/B) under identical
  pieces/gates ⇒ sig miss ⇒ strip+rescan re-appends tail onto new static arrays.
  Without it the skip is permanent walk-through walls. This is the binding
  fixture E4.
- **`hp` component (R4b):** carried by `serialize()` (`base.js:416`:
  `{type, cell, rot, hp}` per piece), so kill-to-rubble (`hp>0→0`, collider
  skipped at `:4538`) and repair (`hp→max`) both miss the guard. A
  type/cell/rot-only key would leave rubble colliders / missing repaired walls
  (fixture E5; collider/enclosure agreement also asserted by enclshadow F7).
- **Gate component:** `gateOpenBySite[site.id]` covers toggle (`setGateOpen
  :4612-4620`) and orphan-prune outcomes (`:4547-4553`); compute/store sig
  **after prune** at `:4554` so stored sig is post-prune (next call's pre-prune
  candidate then matches, since prune already deleted orphans in memory).
  Rotated/removed gates change `serialize()` ⇒ miss regardless.
- **Skip scope (S3):** skip *only* strip+rescan (`:4522-4546`) on sig hit;
  prune/visual side-effects must not be silently frozen — either run prune
  unconditionally (≤64 keys, cheap) before the hit test folds in, or document
  sig-hit ⇒ prune already applied for this exact serialize/gates state
  (orphan creation always changes serialize). Gate visuals (`rebuildGateVisuals
  :4555`, `BoxGeometry` churn `rebuildtrig` R5): rebuild only when the gate
  subset of sig changed — separate cheap pre-filter, not epoch's job.
- **Store timing:** set `lastCollSig` only after bump+prune at `:4554`, using
  the *post-bump* `collVersion` (C bumps at `:4554`); next call's candidate
  reads the same post-bump epoch ⇒ hit. Store-before-bump would mismatch by one
  forever (guard never hits — safe but useless; E8/E9 catch it).
- **Enclosure (S4):** `enclosureSignature()` (enclshadow §2.5, `:173-178`:
  `site.id + serialize + gateMap`) gains the epoch prefix
  `collVersion + '|' + …` and its single hook stays after prune at `:4554`
  (`ensureEnclosureShadow()` between `:4554` and `:4555`). Queued behind S3
  for one reason: enclosure-from-pieces is correct without epoch today, but
  once it (or its probe) is read alongside colliders, a shared epoch prevents
  "enclosed=true while tail colliders are stale" split-brain. Its failure
  isolation (catch ⇒ `enclSig=''`, retry next call, enclshadow §2.6) is
  unchanged and must never block the C bump — bump first, enclosure after.

### 3.3 `__rsw` probe exposure

Existing hooks: `__rsw.town` (`:2420`), `__rsw.baseColliders` count (`:4554`),
`__rsw.rebuildBaseColliders` (`:5259`), raw `__rsw.base` (`:5232`),
`__rsw.gateState()` (`:5265`). Epoch is a module `let`, unreachable today.
Add, in the `initBase` probe block beside `:5259/:5265` (spec only):

```js
window.__rsw.collState = () => ({           // fresh object per call (gateState :5265 pattern)
  collVersion, collBuiltVersion, dirty: collBuiltVersion !== collVersion,
  rebuilds: collRebuilds, buildings: town.buildings.length,
  tail: baseTailPolys.length, lastSig: lastCollSig });
window.__rsw.colliderAudit = () => { /* §4: buildings vs static+expectedTail */ };
```

Never `window.__rsw.collVersion = collVersion` (number snapshot freezes at
assignment — the `survivalDay` bridge needs manual re-sync at `:5896` etc.;
follow `buildMode` arrow `:5233` or the `manual` getter `:5354` instead).
`collState()` is JSON-safe and sufficient for every fixture in §5.

## 4. Top risks

1. **Missed future bump site (highest).** Any new `town.buildings =/push`
   outside A/B/C silently stales index+guard. Mitigation: §1 grep is the
   contract; add `colliderAudit()` assertion (`indexCount/buildings.length`
   vs `staticB+expectedTail`) after every trigger (`rebuildtrig` §6) and
   re-grep in review. Epoch cannot self-detect a site that doesn't bump it.
2. **Guard-without-epoch (the bug this spec exists to prevent).** Shipping
   S3/S4 sig as `site|serialize|gates` alone: A/B replacement + unchanged
   pieces ⇒ skip ⇒ tail never re-appended (permanent). E4 is binding.
3. **hp-blind key.** Type/cell/rot-only sig misses rubble/repair transitions
   (`:4538`). Mitigated by construction: key uses full `serialize()`; E5 pins it.
4. **Bump/store ordering.** Bump at `:4554` but store `lastCollSig` with
   pre-bump epoch ⇒ guard never hits (benign) or, inverted, bump after store
   with early-return paths ⇒ hit on stale arrays (malign). Spec §3.2 order +
   E3/E9 delta pins.
5. **Raw-bypass blindness (scope limit, not fixed by epoch).** `__rsw.base`
   (`:5232`) `tryPlace/removeAt/load` mutate pieces+meshes with **no**
   rebuild and no bump (`rebuildtrig` R1): epoch+index stay mutually
   consistent while both disagree with pieces until the next wrapper/C call
   (whose sig *does* catch it via `serialize()`). Fixture E6 asserts
   audit *detection*, pinning the known window. Fix belongs to a `base.js`
   dirty-hook slice, explicitly out of S1–S4.
6. **Exception-after-mutation (`base.js` push-then-rebuildMeshes, R3).**
   Wrapper skips C on `!r.ok` ⇒ no bump ⇒ index faithful to stale arrays;
   audit length-mismatch is the detector. No revert path today.
7. **Cost misread.** Bumps are free; S2 first-build after each bump is
   ~7.7k inserts on an event tick (placement/gate), asserted non-recurring
   per tick by `spatialindex` §5b. Phone proof remains a soak (§5), desktop
   counters are supporting only. Overflow: none (JS safe int ≫ event counts).

## 5. Slice order + proof bar

### Slices (binding order)

| Slice | Content | Behaviour change |
|---|---|---|
| S1 | §2.1 state + 3 bumps + `collState()` probe | None observable in play; epoch readable |
| S2 | Spatial index consumer in `pushOut` + `?coll=linear\|grid` dual-run (`spatialindex` §4–§5) | Index path; parity gate before default flip |
| S3 | Rebuild skip-guard, key `epoch\|site\|serialize\|gates`, store post-prune/post-bump at `:4554`; gate-visual pre-filter | Skips redundant strip/rescan (exit-build, same-site switch) |
| S4 | Enclosure sig epoch prefix + hook at `:4554` (enclshadow S) | Shadow telemetry only; no live factor change |

Out of scope (named, not hinted): incremental tail splice, pooled gate
geometry, raw-bypass dirty hook, `pushOutExtra` bbox cache — separate slices.

### Proof bar (stale-collider scenarios — all binding, zero mismatches)

Fixtures drive via `__rsw` wrappers (`basePlaceAt :5235`, `baseRemoveSelected
:5236`, `applyDamage :5241`, `rebuildBaseColliders :5259`, `switchSite :5262`,
`baseReset :5266`) unless stated raw. After each: `collState()` +
`town.buildings.length === staticB + expectedTail(hp>0 ∧ ¬walk ∧ ¬open-gate)`
+ no duplicate tail pts (`Set` size) + `__rsw.baseColliders` agrees.

| # | Scenario | Pass |
|---|---|---|
| E1 | Boot: A bumped once (`collVersion=1` after buildWorld, `built=-1`); first `pushOut` builds index, `built===version`, count===length | delta A = 1 |
| E2 | Probe re-run `mergeBlenderCollision(rects)` post-boot | delta B = 1; next pushOut rebuilds; ghost-drops stay dropped; no dup rects |
| E3 | Place fence via `basePlaceAt`, then exit-build (second C) | delta C = 1 per completed C (S1/S2); tail present after both; S3: second call sig-hit, `collRebuilds` unchanged, tail still present |
| **E4** | **Place wall → C (sig S, epoch N) → forced B (epoch N+1, tail dropped) → C with unchanged pieces/gates** | **Tail re-appended (epoch in sig ⇒ miss); `pushOut` at wall centre hits. A guard without epoch fails this — the R4a trap** |
| **E5** | **Place wall → C → `applyDamage` kill-to-rubble (`hp=0`) → C → repair → C** | **Collider removed then restored; `baseColliders` −1/+1; `pushOut` passes then hits. Fails if sig omits `hp` — the R4b trap** |
| E6 | Raw `__rsw.base.removeAt` (no C) | Epoch/index unchanged (pinned known-stale); `colliderAudit()` reports mismatch; next wrapper C (sig miss via serialize) restores agreement |
| E7 | Gate open→close via `toggleGateAt :5260` | Each C delta=1; tail drops/restores gate pts; closed-gate visual count == intact closed gates |
| E8 | Bump accounting across A/B/C + dual-run parity sweep (`spatialindex` §5a: ≥10⁶ calls, strict `dx/dy/hit` equality, extension counter >0) | Every site delta exactly 1; zero parity mismatches incl. mid-sweep place/gate toggles |
| E9 | Boot-order pin: probe between `:6981` merge and `:5282` ready-rebuild | `dirty=true` in window; after `:5282` `dirty=false`, tail present, no stranded pre-merge tail |
| E10 | `switchSite` other-site → back (`:4980` path) | Epoch bumps per C; tail matches active site only; switch-back restores |

Plus carried gates (not re-litigated here): `spatialindex` §5b tick counters
(bbox p99 ≤ 20/call, rebuilds/tick = 0 steady) and the phone 10-min Safari
soak (minute-10 fps ≥ 80% minute-1) — desktop/headless evidence never equals
phone acceptance. Runtime static count `staticB` must be printed by the S1
probe at boot; §5 arithmetic recomputed if it differs >10% from ≈3,665.

---
Skipped: browser/device run and any code change (cloud/light lane). Risk the
owner must know: epoch+S2 are safe to land alone, but S3/S4 must not ship
ahead of the epoch or keyed without `hp` — those two orderings are exactly
how this design creates the stale colliders it exists to prevent (E4/E5).
