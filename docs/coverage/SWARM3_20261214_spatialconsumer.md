# SWARM3 2026-12-14 — Spatial-index consumer (`pushOut`) implementation spec

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified
`git rev-parse --short HEAD` = `93fc92e` this pass). `web/game.js` targeted,
read-only (cloud/light lane: no code edits, no browser). This is the **S2
consumer** spec for the collepoch lane (`SWARM3_20261214_collepoch.md`):
**S1 epoch bumps + `collState()` probe land alone first; S2 (this spec) is the
first real consumer; S3 rebuild guard / S4 enclosure stay queued behind it.**
Inputs: `SWARM3_20261214_spatialindex.md` (design origin — §3.2's extension
wording is pinned to runnable form in §3.4 below, incl. an exhaustion clause
that spec left implicit), `SWARM3_20261214_collepoch.md` §1–§3 (S1 contract).
**Diff snippets are design only — NOT applied.** Today shipped code has no
`collVersion`, no index, no `addBB` (grep `collVersion|addBB` in `web/`: 0 hits).

## Verdict: **READY TO IMPLEMENT AS S2 — blocked only on S1 landing first**

One file (`web/game.js`), zero call-site edits, bit-identical `[dx, dy, hit]`
iff three pins hold: (1) candidates processed **ascending by town index**
(drift order = linear order), (2) the per-building body (`:3808-3828`) is
reused **verbatim**, (3) extension re-query fires on covered-box exit —
including after the candidate list is exhausted — and merges only ids
`> lastDone`. `collVersion` consumption is one lazy check at the head of the
grid path (`collBuiltVersion !== collVersion → buildCollIndex()`); S2 adds
**no** new bump sites (double-bumping would corrupt S1's delta accounting).
Landing order: S2a dual-run default-`linear` → §5 parity gate → S2b one-line
default flip to `grid` → soak → S2c remove linear fallback. Do not flip the
default on the strength of the static candidate counts alone.

## Glossary (6)

| Term | Meaning |
|---|---|
| Candidate | Building **index** (position in `town.buildings`) inserted in ≥1 queried cell; still subject to the `:3807` bbox reject at the drifted point before any polygon work. A superset filter, never a result. |
| Covered box | `[cx−Q, cx+Q] × [cy−Q, cy+Q]`, `Q = r+4`, around the last query centre. While the drifted point stays inside it **shrunk by `r`**, every building the linear scan could not reject is already a candidate. |
| Drift / `lastDone` | Accumulated `dx,dy` (`:3806,3826-3827`) / highest building index already processed **this call**. Extension may only add ids `> lastDone` — smaller ids were already tested at their turn (re-adding double-applies pushes). |
| Epoch consumption | S2 reads `collVersion` (S1 counter) exactly once per `pushOut` grid call: `!== collBuiltVersion` ⇒ rebuild index, then adopt. Equality = arrays unchanged at every S1 site (§1). |
| Dual-run | `?coll=linear\|grid\|dual`: both implementations execute per call with strict-equality assertion. The S2a validation mode; default stays `linear` until §5 passes. |
| Bbox test | One `:3807` reject evaluation. Linear: `B≈3,665`/call. Indexed: 1 per candidate processed (counted in `collStats`). The hardware-independent cost unit. |

## 1. Consumer audit (HEAD `93fc92e`, grep-exhaustive)

### `pushOut` and all its callers

`pushOut(x, y, r)` (`game.js:3802-3831`): scans `town.buildings` ascending
(`:3804`), tests the **drifted** point `cx,cy = x+dx, y+dy` (`:3806`), bbox-
rejects (`:3807`), then `pointInPoly` (`:3809`) + per-edge `hypot` (`:3817`);
a hit **accumulates** into `dx,dy` (`:3826-3827`), so processing order is
semantically load-bearing (inside-push `push = bd + r` `:3825` can move the
point metres). Fresh `[dx, dy, hit]` per call (`:3830`). Grep `pushOut(` over
`web/game.js` returns exactly the definition + 3 call sites:

| Site | r | Calls/tick | Notes |
|---|---|---|---|
| Player body `:6347` (offsets `:6344`) | `max(0.3, V.w/2)` `:6343`, ≤1.025 | 3 (front/mid/rear) | Day peak = 3 |
| Hollow spawn `:6774` | 0.5 | ≤1 per spawn (4.5 s `:6794`) | Ring 24–38 m (`:6769`) can land **inside** a footprint — the big-inside-push / extension case |
| Hollow chase `:6819` | 0.45 | ≤18, only while `d > 0.9` (`:6816`), cap `:6792` | Night peak **21** total |
| Probe exposure `:2420` (`__rsw.pushOut`) | — | — | Dispatcher keeps the name/signature; probes unaffected |

### Non-consumers (explicitly unchanged by S2)

- **`pushOutExtra` (`:3836-3872`)**, player-only site `:6362` over the tiny
  separate `extraColliders` list (`:2409`), bbox recomputed per call
  (`:3841-3847`). Out of S2 scope (optional later bbox-cache slice,
  spatialindex §4.4). Hollow never calls it — pre-existing gap, not S2's.
- **Traffic / peds: 0 `pushOut` calls** (grep-exhaustive above). Traffic uses
  its own oriented-box test; peds follow paths. A future avoidance broadphase
  is a separate consumer.
- **Camera clamp (`:6605`)** scans `town.buildingBB` live per frame — could
  reuse `collGrid` later, but its ray needs range-ordered segment hits, not
  point candidates. Not S2.
- **Placement grids** `bGrid`/`rGrid` (`:3402`, `:3422`, both `Grid(28)`) are
  local to `buildWorld`, insert **centre-only** (`:3421`), and mirror the
  pre-ghost-drop set — the *instance* cannot be retained for runtime queries.
  The reusable asset is the `Grid` **class** (`:2617-2637`: `_key :2619`,
  `add :2620`, `forNear :2626`). `clearOfBuildings :2646`,
  `nearestRoadPoint :2653`, `findDowntown` (`:3431`) keep using it untouched.
- **`initSurvival` loot routing** reads `town.buildings` at boot (`:6873`,
  before the `:6981` merge) — a live-array read, not an index consumer.

### Mutation sites S1 already owns (S2 adds no bumps)

Only three places assign/push the `buildings`/`buildingBB` pair:

| Site | Lines | S1 bump (collepoch §2.2) |
|---|---|---|
| A `buildWorld` initial fill | `:3384-3394` | after `:3394`, once |
| B `mergeBlenderCollision` replace+append rects | `:2320-2325` | after `:2325`, once |
| C `rebuildBaseColliders` strip (`:4528-4529`) + tail pushes (`:4543-4544`) | def `:4520`, early-return `:4521` (no bump) | at `:4554`, once per completed call |

Boot order `buildWorld :6969` → `initBase :6979` → `mergeBlenderCollision
:6981` → `base.ready` rebuild `:5282`: the lazy build at first `pushOut`
absorbs any ordering; between `:6981` and `:5282` `collState().dirty` is
true and the first grid call builds from whatever the arrays then hold.

## 2. Precondition — S1 contract S2 consumes (do not redeclare)

```js
// --- S1 (collepoch §2.1, after town literal :2403) — ALREADY LANDED BEFORE S2 ---
let collVersion = 0, collBuiltVersion = -1;   // built=-1 ⇒ dirty until first build
let collRebuilds = 0;
window.__rsw.collState = () => ({ collVersion, collBuiltVersion,
  dirty: collBuiltVersion !== collVersion, rebuilds: collRebuilds,
  buildings: town.buildings.length, tail: baseTailPolys.length, /* … */ });
```

If S1 lands under different names, adapt S2's references — never add a second
counter. S1's §5 fixtures (E1–E10) gate S2 starting, not vice versa.

## 3. S2 spec

Line anchors are HEAD `93fc92e` pre-S1; S1 shifts later lines by a few —
grep anchors (`class Grid`, `function pushOut`) are authoritative.

### 3.1 `Grid.addBB` — multi-cell range insertion, cell 28 (spec only)

Inserted into the class at `:2617`, after `add` (`:2625`). `add`/`forNear`
semantics unchanged. Cell **28** kept from spatialindex §3.1 (both existing
grids use it; mean 4.5 candidates/query at rect centres, ~7.7k entries).

```js
// --- spec only: inside class Grid, after add() (:2620-2625) ---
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

The finite/ordered guard is load-bearing: a degenerate bbox (`±Infinity`
from an empty footprint) would otherwise loop forever — the linear scan
tolerates it (reject never fires, zero-edge loop no-ops). `_key` collisions
(`:2619`) are safe: they yield false candidates the `:3807` reject filters,
never hide a true one (id is inserted under every overlapped cell's key).
Negative coordinates are fine — `Math.floor` division is used by both
`add`/`forNear` today.

### 3.2 Index state + lazy build (spec only)

Placed in the collision section just above `pushOut` (after `pointInPoly`,
`:3799`):

```js
// --- spec only: module state + builder (consumes S1 collVersion) ---
let collGrid = null, collEntries = 0;
let collStamp = new Int32Array(0), collNonce = 0;
let collCand = [];                       // scratch; pushOutGrid is non-reentrant (see §4 R5)
let collStats = { calls: 0, bboxTests: 0, extensions: 0, lastCand: 0, maxCand: 0 };
function buildCollIndex() {
  collGrid = new Grid(28);
  collEntries = 0;
  for (let i = 0; i < town.buildings.length; i++)
    collEntries += collGrid.addBB(town.buildingBB[i], i);
  if (collStamp.length < town.buildings.length)
    collStamp = new Int32Array(town.buildings.length);
  collBuiltVersion = collVersion;        // adopt epoch only after the build completes
  collRebuilds++;
}
function collCollect(cx, cy, Q, afterId, nonce, out) {   // the only query API S2 needs
  collGrid.forNear(cx, cy, Q, id => {
    if (id > afterId && collStamp[id] !== nonce) { collStamp[id] = nonce; out.push(id); }
  });
}
```

Query API decision: **reuse `Grid.forNear(x, y, Q, cb)` (`:2626`) verbatim** —
it already enumerates exactly the cells overlapped by the `[x±Q]²` square.
No new query method on `Grid`; `collCollect` is the dedup+cursor filter
wrapper. Stamp: one nonce per `pushOut` call (not per re-query), so extension
merges dedup against still-queued ids; `id > afterId` additionally excludes
processed ids. Nonce overflow guard lives in `pushOutGrid` (below) — at
≤39 calls/tick `2³¹` is ~2 years of continuous play; the guard is 2 lines.

### 3.3 `pushOutLinear` extraction + dispatcher (spec only)

Rename-only: current `pushOut` body (`:3802-3831`) becomes `pushOutLinear`,
**byte-identical except the function name**. Dispatcher keeps the public
name probes/callers use (`:2420, :6347, :6774, :6819` unchanged):

```js
// --- spec only: replaces the pushOut declaration head at :3802 ---
const collModeParam = new URLSearchParams(location.search).get('coll'); // precedent :2362
let collMode = ['linear', 'grid', 'dual'].includes(collModeParam) ? collModeParam : 'linear'; // S2b flips default to 'grid'
let collMismatchCount = 0; const collMismatchFirst = [];
function pushOut(x, y, r) {
  if (collMode === 'grid') return pushOutGrid(x, y, r);
  if (collMode === 'dual') {
    const lin = pushOutLinear(x, y, r), grd = pushOutGrid(x, y, r);
    if (lin[0] !== grd[0] || lin[1] !== grd[1] || lin[2] !== grd[2]) {
      collMismatchCount++;
      if (collMismatchFirst.length < 10) collMismatchFirst.push({ x, y, r, lin, grd, v: collVersion });
    }
    return grd;
  }
  return pushOutLinear(x, y, r);
}
```

### 3.4 `pushOutGrid` — drift-order-preserving query loop (spec only)

The correctness core. `Q = r + 4` is a *performance* knob; correctness comes
from the covered-box invariant + extension, independent of `Q` (as long as
`Q − r = 4 > 0`). Body lines marked verbatim are `:3808-3828` with `cx, cy`
hoisted to the loop head (same values, same arithmetic).

```js
// --- spec only: new function, placed beside pushOutLinear ---
function pushOutGrid(x, y, r) {
  if (collBuiltVersion !== collVersion) buildCollIndex();   // <-- the epoch consumption
  collStats.calls++;
  const Q = r + 4;
  if (collNonce >= 2147483647) { collStamp.fill(0); collNonce = 0; }
  const nonce = ++collNonce;
  const cand = collCand; cand.length = 0;
  let dx = 0, dy = 0, hit = false, lastDone = -1, ci = 0;
  let covMinX = x - Q, covMaxX = x + Q, covMinY = y - Q, covMaxY = y + Q;
  collCollect(x, y, Q, lastDone, nonce, cand);
  cand.sort((a, b) => a - b);
  while (true) {
    const cx = x + dx, cy = y + dy;
    if (cx < covMinX + r || cx > covMaxX - r || cy < covMinY + r || cy > covMaxY - r) {
      collCollect(cx, cy, Q, lastDone, nonce, cand);        // only ids > lastDone
      cand.sort((a, b) => a - b);                            // processed prefix (≤ lastDone) unaffected
      covMinX = cx - Q; covMaxX = cx + Q; covMinY = cy - Q; covMaxY = cy + Q;
      collStats.extensions++;
      if (ci >= cand.length) break;                          // exhausted AND nothing new nearby ⇒ done
    } else if (ci >= cand.length) break;
    const b = cand[ci++]; lastDone = b; collStats.bboxTests++;
    const bb = town.buildingBB[b];
    if (cx < bb[0] - r || cx > bb[1] + r || cy < bb[2] - r || cy > bb[3] + r) continue;  // :3807 verbatim
    const pts = town.buildings[b];
    const inside = pointInPoly(cx, cy, pts);                 // :3809+
    let bx = 0, by = 0, bd = Infinity;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], c = pts[(i + 1) % pts.length];
      const ex = c[0] - a[0], ey = c[1] - a[1];
      const l2 = ex * ex + ey * ey || 1e-9;
      const t = clamp(((cx - a[0]) * ex + (cy - a[1]) * ey) / l2, 0, 1);
      const qx = a[0] + ex * t, qy = a[1] + ey * t;
      const dist = Math.hypot(cx - qx, cy - qy);
      if (dist < bd) { bd = dist; bx = qx; by = qy; }
    }
    if (inside || bd < r) {
      hit = true;
      let nx = cx - bx, ny = cy - by;
      const nl = Math.hypot(nx, ny) || 1e-9;
      let push = r - bd;
      if (inside) { nx = -nx; ny = -ny; push = bd + r; }
      dx += nx / nl * push;
      dy += ny / nl * push;
    }
  }
  collStats.lastCand = ci;
  if (ci > collStats.maxCand) collStats.maxCand = ci;
  return [dx, dy, hit];
}
```

Why this is bit-identical (induction on index): assume all buildings `< k`
matched the linear scan, so `dx,dy` at step `k` match. Building `k` is
tested iff its `r`-expanded bbox contains `(cx,cy)`; the covered box
contains `cx ± r` whenever `k` is reached — either it never exited, or the
extension fired **before** `k` (including the exhaustion branch: candidates
ran out while drifted outside) and inserted `k` (its bbox overlaps the new
Q-square since it contains a point within `r` of `cx,cy`). Hence
candidate ⇔ linear survivor, ascending order, same op sequence ⇒ same
bits. Termination: each extension either adds ≥1 finite id or is followed
by processing a queued candidate; `lastDone` strictly advances per process.

### 3.5 Probe exposure (spec only)

Beside S1's `collState()` in the `initBase` probe block (`:5259-5266`
region). Companion function — S1's shape is extended, never edited:

```js
window.__rsw.collIndexState = () => ({
  mode: collMode, version: collVersion, builtVersion: collBuiltVersion,
  entries: collEntries, buildings: town.buildings.length,
  stats: { ...collStats }, mismatches: collMismatchCount,
  firstMismatch: collMismatchFirst[0] || null });
```

## 4. Top risks

1. **Order drift = silently wrong physics.** Any non-ascending processing
   (missing sort, extension merge admitting `≤ lastDone`) changes the
   `dx,dy` accumulation (`:3826-3827`) → different bail/friction outcomes
   (`:6354-6357`) with no error raised. Mitigation: §3.4 pins + §5 strict
   dual-run as the merge gate; review must diff the verbatim body against
   `:3808-3828` char-by-char.
2. **Extension missed at exhaustion (the trap this spec pins explicitly).**
   If the final candidate's inside-push (`bd + r`, `:3825`, up to ~24 m p99)
   exits the covered box, ids never queried can now hit at the drifted
   point — the linear scan tests them, a naive loop that just ends misses
   them. Mitigation: the `if (ci >= cand.length) break;` **inside** the
   extension branch (§3.4); §5-P2 inside-footprint seeds with
   `extensions > 0` required specifically there.
3. **Missed future bump site.** Any new `town.buildings =/push` outside
   A/B/C (§1) leaves `builtVersion === collVersion` over changed arrays —
   stale index with no detector inside `pushOut`. Mitigation: grep contract
   in review; assert `collIndexState().entries`-backed
   `buildings === town.buildings.length` and S1's `colliderAudit()` after
   every trigger (collepoch E-fixtures). Epoch cannot self-detect a site
   that doesn't bump it.
4. **Degenerate/huge bboxes in `addBB`.** Infinite/inverted BB → guarded
   (§3.1, returns 0). A legitimately huge footprint (max kept ≈264 m)
   inserts ~70 cells once — fine; but assert `entries` is sane
   (≈7.7k expected; >10× `buildings` ⇒ investigate before shipping).
5. **Scratch reuse assumes non-reentrancy.** `collCand`/`collStamp` are
   module scratch; safe iff nothing inside the `forNear` callback re-enters
   `pushOutGrid` (today: callback is internal only). Dual mode runs linear
   then grid **sequentially** per point — never nested. Pin with a comment
   at the scratch declarations; revisit if a future caller wraps `pushOut`.
6. **Perf claim is a test-count, not ms.** ~810× fewer bbox tests
   (spatialindex §3.3) but sort of ≤~13 ids + Map lookups floor the saving;
   rebuild spike (~7.7k inserts) lands on a placement/gate tick. §5
   counters + carried phone soak decide; quote no ms figure pre-soak.

## 5. Slice order (after S1) + proof bar

### Slices

| Slice | Content | Behaviour change |
|---|---|---|
| S1 | Epoch bumps (A/B/C) + `collState()` probe (collepoch §2) | None observable |
| **S2a** | §3.1–3.5: `addBB`, index state/build, `pushOutLinear` extraction, `pushOutGrid`, dispatcher `?coll=` default **`linear`**, `collParitySweep` probe | None by default; `?coll=grid\|dual` opt-in |
| Gate | §5 proof below, all binding | — |
| S2b | One-line default flip `'linear'` → `'grid'` | Indexed path live; `?coll=linear` fallback retained |
| S2c | After one phone soak: delete linear path + dual dispatch | Cleanup only |
| S3/S4 | Rebuild guard / enclosure sig (collepoch §3.2) | Queued behind S2, unchanged |

### Proof bar — ≥10⁶ swept-call parity (binding, zero mismatches)

Harness: `window.__rsw.collParitySweep({target, rs})` added in S2a beside
§3.5. For each point it calls `pushOutLinear` **and** `pushOutGrid` and
asserts `a[0]===b[0] && a[1]===b[1] && a[2]===b[2]` (strict `===` — `-0`
vs `0` compares equal and is downstream-identical; report `Object.is`
divergences informationally only). Deterministic phases, `target` default
1,000,000 points (2M executions):

- **P1 downtown lattice:** `town.spawn` (`:3432`, `{x,y,h}` per `:6697`) ±210 m
  at 1 m step (421² = 177,241 pts), `r` cycling `{0.3, 0.45, 0.5, 0.925, 1.025}`
  (the player/Hollow radii: `:6343, :6774, :6819`).
- **P2 inside-footprint seeds:** 10 largest bboxes by area — centre, corners
  inset by `r`, interior lattice at 2 m — × all 5 radii. **Pass requires
  `extensions` delta during P2 > 0** (proves the §3.4 backstop ran, incl.
  exhaustion branch — not merely untested).
- **P3 seeded fill:** mulberry32 (seed `0xC011`) scatter inside `town.bounds`
  (`:3342`), radii cycling, until `calls === target` exactly.
- **Mutation halves:** run sweep to `target/2`; caller places a piece and
  toggles a gate via `__rsw.basePlaceAt` / `__rsw.toggleGateAt` (`:5235`,
  `:5260` → C rebuild `:4403`, `:4639`, bumps epoch); run remaining half.
  Assert: second half zero mismatches, `collVersion` delta ≥1 across the
  mutation, `collRebuilds` delta exactly 1 (first grid call after mutation),
  `collBuiltVersion === collVersion` at sweep end.
- **Counters:** candidates/call **p99 ≤ 20** (per-call `collStats.lastCand`
  histogram from the sweep; static sim expects max ≈13 at rect centres —
  downtown seams get margin, printed max reported regardless);
  `collRebuilds` delta across each static half = 0 after warmup;
  `bboxTests` total printed vs linear baseline `calls × buildings.length`.
- **Carried gates (not re-litigated):** collepoch E1–E10 epoch accounting
  (delta=1 per A/B/C site, E4/E5 traps) and the thermal phone gate — 10-min
  iOS Safari soak post-S2b, minute-10 fps ≥ 80% of minute-1. Desktop/sweep
  evidence is supporting only, never phone acceptance.

Pass = **zero mismatches over ≥10⁶ points** + P2 extensions > 0 + mutation
half clean + counters within bounds. Any single mismatch blocks S2b; the
first mismatch record (`collMismatchFirst`-shape: `x,y,r,lin,grid,v`)
must be attached to the blocking report verbatim.

---
Skipped: no code applied, no browser/device run (lane). Supporting check:
the §3.4 loop was transcribed once into a throwaway Node script outside the
repo (seeded synthetic world, 603 colliders incl. overlapping chains and a
600 m footprint, 201k calls vs the linear body): 0 mismatches, 96,917
extensions, rebuild-on-bump OK — transcription evidence only; the binding
bar remains the in-game §5 sweep on shipped data. Risk the owner must know:
S2 is safe under `linear` default even if wrong, but flipping the default
(S2b) before §5 is green converts a dormant bug into live physics drift.
