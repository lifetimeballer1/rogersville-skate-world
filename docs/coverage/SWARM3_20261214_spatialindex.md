# SWARM3 2026-12-14 — Collider spatial index implementation spec

Scope: `web/game.js` at HEAD `93fc92e`, read-only (cloud/light lane: no
code edits, no browser). Inputs: `SWARM3_20261214_aibudget.md` §1/§4
(`pushOut` row, slice M), `SWARM3_20261214_thermal.md` Risk 4 / slice M1.
Diff snippets below are **spec only — NOT applied**.

## Verdict: **SPEC READY — one-file, behaviour-identical change; ~800× fewer bbox tests**

`pushOut` (`game.js:3802-3831`) linearly scans every runtime collider on
every call, ≤21 calls/tick at night peak (≤39 if the specced Hollow
separation repair pass lands) — ≈77k–143k bbox tests/tick at 60 Hz
against a build-time `Grid` that already exists but is discarded.
Reusing that `Grid` class (cell 28, multi-cell insertion, index-ordered
candidates, drift-extension re-query) cuts bbox tests to ≈95/tick
night peak — **provably bit-identical results**, because candidate
processing order and the per-building math are unchanged; the index
only skips buildings the linear scan's own bbox reject (`:3807`)
would skip. The two genuine risks are ordering drift (mitigated by
sort + extension, §3.2) and stale index after collider-array
replacement (mitigated by a version counter, §3.4). No call-site
changes; traffic and peds never call `pushOut` today (§2).

## Glossary (6)

- **Candidate** — a collider whose bbox overlaps a queried cell; still
  subject to the existing bbox reject at `game.js:3807` before any
  polygon work. Candidates are a superset filter, never a result.
- **Multi-cell insertion** — inserting a collider's id into *every*
  grid cell its bbox overlaps (vs the build-time grid's centre-only
  insertion at `:3421`). Required so a 60 m rect is found by a 1 m
  query at its far edge.
- **Covered box / extension** — the square region a query has
  provably covered; if accumulated pushes move the test point outside
  it, a fresh query around the new point adds the still-unprocessed
  candidates. The correctness backstop for large inside-pushes (§3.2).
- **CollVersion** — monotonic counter bumped wherever
  `town.buildings`/`town.buildingBB` are replaced or appended to
  (`:2320-2325`, `:4528-4544`); a stale index rebuilds lazily on the
  next `pushOut`.
- **Base tail** — the ≤64 base-structure footprints appended to
  `town.buildings` by `rebuildBaseColliders` (`:4520-4556`); part of
  the same index, rebuilt on the same version bump (event-only).
- **Bbox test** — one iteration of the `game.js:3807` reject (4
  compares). The hardware-independent cost unit this spec budgets.

## 1. Current scan audit (HEAD `93fc92e`, `seen` in code)

`pushOut(x, y, r)` (`:3802-3831`): iterates `town.buildings` in array
order; per building, bbox-rejects at the *drifted* point
`cx = x + dx, cy = y + dy` (`:3806-3807`, dx/dy accumulate pushes from
earlier buildings — order is semantically load-bearing); survivors pay
`pointInPoly` + per-edge `hypot` (`:3809-3819`); a hit adds its push to
dx/dy (`:3820-3828`). Returns fresh `[dx, dy, hit]` (`:3830`).

**Runtime collider count B ≈ 3,665** (computed from shipped data,
static arithmetic): 1,226 of 2,557 `town.json` buildings survive
`mergeBlenderCollision`'s terrain-overlap keep rule (`:2314`, before
the ≤7 frontage/parcel ghost drops at `:2310-2313`), plus all **2,439**
Blender rects appended at `:2322-2325`, plus ≤64 base tail. Rect size
distribution (2,439 rects): w/h p50 ≈ 5.2 m, p90 ≈ 15 m, p99 ≈ 34 m;
bbox half-diagonal p50 4.0 m, p90 9.2 m, p99 23.9 m, max 39.3 m. Kept
OSM footprints run larger (max 264 m — outside-terrain parcels kept by
`:2314`).

The build-time grids (`:3402` `bGrid`, `:3422` `rGrid`, `Grid(28)`,
class at `:2617-2637`) are **local to `buildWorld`** and cannot simply
be retained: `bGrid` inserts each bbox **centre-only** (`:3421`), so a
small-radius runtime query would miss large footprints;
its contents mirror the *pre-ghost-drop* merged set (`:3397-3421`),
so it includes footprints `mergeBlenderCollision` later drops; it
stores bare bboxes with no town index; and it is never rebuilt when
the collider arrays are replaced (`:2320`, `:4528`). The reusable
asset is the `Grid` *class* (hash map of cells, `forNear` square
query), not the instance.

## 2. Call sites (all of them — grep `pushOut(` / `pushOutExtra(`)

| Site | r | Calls/tick | Notes |
|---|---|---|---|
| Player body (`:6347`, loop over `offs` `:6346`) | `max(0.3, V.w/2)` ≤ 1.025 (`:6343`) | **3** (front/mid/rear; every vehicle satisfies `V.len > 2r`, `:6344` vs table `:198-223`) | Day peak = 3 total |
| Player vs entrance set pieces (`:6362`, `pushOutExtra :3836`) | same r | ≤3, only if `extraColliders.length` (`:6360`) | Separate tiny linear list (barricades + burned car, `web/entrance.js`); bbox recomputed per call (`:3841-3847`). **Out of scope** except optional bb-cache (§4 step 4) |
| Hollow spawn (`:6774`) | 0.5 | ≤1 per spawn (every 4.5 s, `:6794`) | Spawn ring 24–38 m from player can land *inside* a footprint — the big-inside-push case (§3.2) |
| Hollow chase (`:6819`) | 0.45 | ≤18, only while `d > 0.9` (`:6816`) | Night peak total **3 + 18 = 21**; ≤39 with future separation repair pass (aibudget §1) |
| Traffic (`updateTraffic :1787-1900`) | — | **0** | Road-graph driven; player interaction is its own oriented-box test (`:1871-1884`), never `pushOut`. Untouched by this spec; a future avoidance broadphase is a separate consumer |
| Peds (`:2032+`) | — | **0** | Path-following only. Untouched |

Speed does **not** enter the query radius: `pushOut` is positional
(no sweep), max step is bounded by `V.maxV × 1.25` (`:6220`) × dt clamp
0.05 (`:6915`) ≈ 1.38 m/tick worst case — pre-existing tunnelling
behaviour this spec must not change. Query radius depends only on
`r` plus push drift.

## 3. Design spec

### 3.1 Index build (new `buildCollIndex`, reused `Grid` class)

- **Cell size 28 m — keep.** Measured on the merged set (static
  simulation, queries at rect centres, unique candidates):
  cell 28 → mean 4.5, p99 12, max 13, 7,736 total entries (2.1/building);
  cell 16 → mean 4.0, p99 11, 12,109 entries; cell 8 → mean 3.6, 26,451
  entries. Cell 28 loses only ~20% candidate count vs 16, matches both
  existing grids (`:3402`, `:3422`), and touches ≤4 cells per query at
  these radii. Entries are one int each; memory is noise either way.
- Insert building **index** `i` (position in current
  `town.buildings`) into every cell overlapped by `town.buildingBB[i]`
  expanded by nothing — the query square (§3.2) supplies the `r`
  margin. Largest kept footprint (264×184 m) inserts ~70 cells once;
  total ≈7.7k entries.
- `Grid` gains one method (`addBB`); `add`/`forNear` placement
  semantics (`:2620-2636`, used by `clearOfBuildings :2646` and
  `nearestRoadPoint :2653`) are **not modified**.
- Hash safety: occupied cells at 28 m = 2,017; `_key` collisions among
  them = **0** (computed over shipped rects). Even a collision is
  safe here — it yields false candidates, which the `:3807` bbox
  reject filters; it can never hide a true candidate, because a
  building is inserted under the key of every cell it overlaps.

### 3.2 Query + identical-order processing (the correctness core)

1. Query cells overlapped by the square `[x−Q, x+Q] × [y−Q, y+Q]`,
   `Q = r + 4` (margin covers chained corner pushes: each
   outside-push is `< r` (`:3824`), chains at a street corner rarely
   exceed 3–4 buildings). Q is a *performance* knob only — step 4
   makes correctness independent of it.
2. **Dedup** via an `Int32Array` stamp array + per-query nonce (no
   per-call `Set` allocation), then **sort ascending by index**.
   Array order *is* the linear scan's order; processing candidates in
   ascending index with the unchanged `:3805-3828` body (including
   the bbox reject at drifted `cx, cy`) reproduces the same
   floating-point accumulation sequence ⇒ bit-identical `[dx, dy, hit]`.
3. **Extension:** after each processed candidate, if `(cx, cy)` has
   left the covered box shrunk by `r`, re-query a fresh Q-square
   around `(cx, cy)`, merge in only ids **greater than the cursor**
   (ids ≤ cursor were already tested by the linear scan at their
   turn — reprocessing would double-apply pushes), keep ascending
   order, continue. Triggered in practice only by inside-pushes
   (`push = bd + r`, `:3825`): Hollow spawn/steps inside a footprint
   (bd ≤ ~half-diagonal, p99 ≈ 24 m for rects). Termination: the
   cursor only advances; ids are finite.
   *Identity argument (induction on index):* assume all hits among
   buildings `< k` match the linear scan, so `dx, dy` at step `k`
   match. Building `k` is tested iff its r-expanded bbox contains
   `(cx, cy)`; the covered box (query square, possibly extended)
   contains `cx ± r` whenever `k` is reached — either it never
   exited, or extension fired before `k` and inserted `k` (its bbox
   overlaps the new query square since it contains a point within
   `r` of `cx`). Hence candidate ⇔ linear-scan survivor, same order,
   same math. ∎
4. Return shape unchanged (`[dx, dy, hit]`); out-param scratch to kill
   the per-call array is a separate thermal-S2 slice, not this one.

### 3.3 Expected test-count reduction (arithmetic, B ≈ 3,665)

| | Bbox tests / call | Player day (3 calls) | Night peak (21 calls) | + repair pass (39) |
|---|---|---|---|---|
| Today (linear) | 3,665 | 10,995/tick | 76,965/tick ≈ 4.62M/s @60 Hz | 142,935/tick |
| Indexed (cell 28) | mean 4.5, p99 12, max 13* | ≈14/tick | ≈95/tick | ≈176/tick |

\*Measured at rect centres (biased near buildings; road points are
sparser). Reduction ≈ **810×** on bbox tests; polygon work for true
neighbours is identical code. No ms claim until the proof bar (§5)
measures — bbox compares also remove 3,665 scattered array reads/call
(cache-miss term the count understates).

### 3.4 Invalidation (collVersion)

Bump `collVersion` and set `collIndexDirty` at exactly the three
array-replacement sites: `buildWorld` initial fill (`:3384-3394`),
`mergeBlenderCollision` (`:2320-2325`), `rebuildBaseColliders`
(`:4528-4529`, appends `:4543-4544`). Lazily rebuild at the top of
`pushOut` when dirty (one-off ≈7.7k inserts on a placement/gate tick,
never per-tick; assert `indexCount === town.buildings.length` after
build). Base tail needs no separate structure: it is rebuilt into the
same index on its version bump — simpler than interleaving a linear
tail scan with sorted static candidates, and rebuild cost on
placement ticks is already dominated by `rebuildGateVisuals`
(`:4555`). Note the pre-existing load-order quirk this preserves
unchanged: `initBase()` (`:6979`) runs before `mergeBlenderCollision`
(`:6981`), so tail colliders added pre-merge are dropped by the
wholesale replacement until the next `rebuildBaseColliders` — the
index faithfully mirrors whatever the arrays hold, as today.

### 3.5 Diff snippets (NOT applied)

```js
// --- spec only: Grid gains range insertion (game.js:2617 class) ---
addBB(bb, item) { // insert into every cell the bbox overlaps
  const c = this.cell;
  const i0 = Math.floor(bb[0] / c), i1 = Math.floor(bb[1] / c);
  const j0 = Math.floor(bb[2] / c), j1 = Math.floor(bb[3] / c);
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
    const k = this._key(i, j);
    let a = this.cells.get(k);
    if (!a) { a = []; this.cells.set(k, a); }
    a.push(item);
  }
}

// --- spec only: module state near town/pushOut ---
let collGrid = null, collVersion = 0, collBuiltVersion = -1;
const collStamp = new Int32Array(8192); let collNonce = 0; // grew on rebuild if B > capacity
function buildCollIndex() {
  collGrid = new Grid(28);
  for (let i = 0; i < town.buildings.length; i++) collGrid.addBB(town.buildingBB[i], i);
  collBuiltVersion = collVersion;
}
// bump sites: after :3394, after :2325, at end of rebuildBaseColliders (:4554): collVersion++

// --- spec only: pushOut head (body :3805-3828 reused verbatim) ---
function pushOut(x, y, r) {
  if (collBuiltVersion !== collVersion) buildCollIndex();
  // candidates: dedup-stamp query of [x±Q]², sort ascending,
  // process with cursor; extension re-query (ids > cursor only)
  // when (x+dx, y+dy) exits covered box shrunk by r. See §3.2.
}
```

## 4. Migration order

1. **Index + version bumps + dual-run flag** (`?coll=linear|grid`,
   default grid after step 2): `pushOut` dispatches; linear path kept
   verbatim behind the flag. No call-site edits.
2. **Parity harness (§5a) green** on the swept fixture, including
   base-tail placement/gate toggles mid-sweep. Only then flip default.
3. **Tick counters** (`pushOutCalls`, `bboxTests`, candidates/call)
   exposed on `window.__rsw` (aibudget slice-S probe consumes them);
   remove the linear fallback after one thermal soak (§5c).
4. *Optional separate slice:* cache `pushOutExtra` bboxes at
   insertion (entrance colliders `:3841-3847` recompute per call) —
   pure-function hoist, results unchanged, doesn't gate steps 1–3.
5. Hollow separation repair pass (aibudget) reuses this index for its
   ≤18 repair-round `pushOut` calls; budget headroom per §3.3.

## 5. Proof bar

**(a) Identical-results assertion (binding).** Dual-run mode: every
`pushOut` call executes both implementations; assert
`dx === dxLin && dy === dyLin && hit === hitLin` (strict equality —
same op order ⇒ same bits; no epsilon). Fixture: 1 m grid sweep over
downtown + Turner Lindsey corridor × `r ∈ {0.3, 0.45, 0.5, 0.925,
1.025}`; plus targeted seeds: points inside the 10 largest footprints
(large-bd inside-pushes ⇒ extension path), Hollow spawn ring
(24–38 m, r=0.5), street corners (push chains), and a mid-sweep
sequence of base placements + gate open/close (invalidation). Pass =
**zero mismatches** over ≥10⁶ dual-run calls, extension counter > 0
(proves the backstop path was exercised, not just untested).

**(b) Tick counts (binding).** Counters asserted per tick-band:
player-only ≤3 calls; night ≤21 (≤39 with repair pass);
bbox tests/call p99 ≤ 20 (measured max 13 at rect centres — margin
for downtown seams); bbox tests/tick ≤ 780 at the 39-call ceiling
(vs 142,935 linear). Rebuild spike reported (ms + entries) on a
placement tick — informational, must not recur per-tick (assert
rebuilds/tick = 0 during steady play).

**(c) Phone gate (unchanged, thermal §Proof).** 10-min iOS Safari
soak: minute-10 fps ≥ 80% of minute-1 at settled governor settings.
Desktop counters above are supporting evidence only.

## Top risks

1. **Order drift = wrong physics, silently.** Any candidate order
   other than ascending index changes accumulation (`:3826-3827`) and
   therefore friction/bail outcomes (`:6354-6357`). Mitigation: sort
   (§3.2) + strict-equality dual-run (§5a) as the merge gate.
2. **Stale index after array replacement** → colliders gained/lost
   wholesale (a *visible* defect: walking through a placed base
   wall). Mitigation: the three version-bump sites are enumerable by
   grepping `town.buildings =` / `town.buildings.push`; §5a includes
   mid-sweep mutation. Missed bump candidate to guard in review:
   any future code touching the arrays must bump — state this in a
   comment at `town` (`:2403`).
3. **Extension bugs** (double-apply if ids ≤ cursor re-added; miss if
   covered-box test uses shrunk-by-r incorrectly). Mitigation: §5a
   inside-footprint seeds with `extensionCount > 0` required.
4. **Stamp-array reuse bugs** (nonce overflow after 2³¹ queries ≈
   never at ≤39/tick; capacity if B grows past 8,192 — grow on
   rebuild). Low.
5. **Perf claim unverified on device** — 810× is a *test-count*
   ratio; polygon work and the remaining per-call overhead (sort of
   ≤13 ids, cell lookups) set the floor. §5b/§5c measure; do not
   quote an ms saving before S9 (aibudget §5) runs.

---
Skipped: no code applied, no browser/device run (lane). B ≈ 3,665 and
all candidate counts are static simulation over shipped `town.json` +
`web/blender_buildings.json` (ghost-drop approximation ≤7 buildings);
runtime B must be printed by the slice-S probe at implementation time
and §3.3 recomputed if it differs by >10%.
