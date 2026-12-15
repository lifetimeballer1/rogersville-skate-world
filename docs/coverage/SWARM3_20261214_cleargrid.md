# SWARM3 2026-12-14 — Clearance grid (expanded-bbox) implementation spec

Scope: junction `rogersville-world` only, HEAD verified `726782d`.
**Spec only — no code edits, no browser run; diff snippets NOT applied.**
Consumer: `SWARM3_20261214_pedside.md` lane S1 (boot scorer needs true
signed distance to building polygons; it warned against reusing the
centre-inserted `bGrid` / `clearOfBuildings` bbox-distance approximation,
pedside §audit last rows + Risk 3). This doc turns pedside's sketch
(`buildClearanceGrid(town.buildings, town.buildingBB, 0.45)`, cell 8 there)
into a sized, proven-complete design. All counts below were recomputed
this pass over shipped `town.json` (2,557 OSM buildings, 510 roads) +
`web/blender_buildings.json` (2,439 rects) = **4,996 union polys,
31,559 vertices** (OSM mean 8.32 v/poly, rects 4.22).

## Verdict: **SPEC READY — new cell-16 expanded-insertion grid, exact signed distance, boot-only cost; do not reuse `bGrid` instance or its bbox semantics**

Build a dedicated clearance grid at ped-scoring time over the post-merge
`town.buildings`/`town.buildingBB` (≈3.66k polys, §2): **cell 16 m**,
insert each polygon index into **every cell its bbox expanded by 0.45 m
overlaps** (never centre-only), and answer `signedDistCapped(x, y, rMax)`
by square-querying the ≤4–9 cells overlapped by `[x±rMax]²`, deduping by
stamp, prefiltering by `bboxDist`, and computing exact polygon distance
only for survivors. At the ped scorer's cap rMax = 6 m this is provably
complete (no poly with true distance < 6 m can be missed, §3.2), costs
**18,010 entries / 10,670 occupied cells at the 4,996-poly union upper
bound** (less post-merge), ~0.13 candidates and ~0.02 exact-polygon
evaluations per ped sample (measured sim, §3.4), and zero per-frame cost.
The grid is *not* the spatialindex `collGrid` (different cell, lifetime,
ordering contract) — share only the `Grid.addBB` primitive (§4). It can
later serve an exact-poly guard at r = 9/11 m, but must not silently
replace the guard-census baseline (§5).

## Glossary (6)

| Term | Meaning here |
|---|---|
| ClearGrid | This spec's index: cell-16 hash grid of polygon **indices** over `town.buildings` (post-merge), insertions = every cell overlapped by bbox+0.45 m. Discardable after boot scoring; retained only for ped placement rejection. |
| Insertion margin | 0.45 m bbox expansion at build time (= ped hard threshold, §3.1). Makes *single-cell* lookup complete for the <0.45 m gate; larger radii use the square query instead of a bigger margin. |
| rMax / sentinel | Per-query cap (ped scorer: 6 m). `signedDistCapped` returns exact signed distance when \|d\| < rMax, else ±rMax as a "≥rMax / deep-inside" sentinel — never to be read as an exact distance. |
| Signed distance | `pointInPoly ? −minEdgeDist : +minEdgeDist` to the nearest polygon (pedside threshold: bad iff < 0.45 m = 0.30 body + 0.15 margin). |
| Candidate | A polygon index found in a queried cell. Superset filter only — still subject to `bboxDist` prefilter + exact edge work. |
| Exact fallback | Per-candidate exact signed distance (pushOut's inner loop, `game.js:3828-3836`, minus the displacement). The step `bGrid`/`bboxDist` cannot do. |

## 1. Current `bGrid` audit (web/game.js @726782d, `seen`)

| Site | Lines | Behaviour / defect for scoring |
|---|---|---|
| `Grid` class | `:2634-2654` (`_key :2636`, `add :2637-2642`, `forNear :2643-2653`) | Single-cell insertion by point; `forNear` scans cells overlapped by the r-box. Reusable class; instance semantics are the problem. |
| `bboxDist` + `clearOfBuildings` | `:2656-2667` | Reject iff any *scanned* bbox is < r away. Bbox distance ≤ true polygon distance (polygon ⊆ bbox), so it over-rejects near L-shaped footprints (notch points score 0) — wrong primitive for side scoring, safe-but-conservative for prop guards. Comment at `:2662` says ">11 m" but r is per-call-site. |
| `bGrid`/`rGrid` build | `:3419`, `:3439-3445` | Both `Grid(28)`, **local to `buildWorld`** — unreachable from `buildPedPaths`. |
| Merged guard set | `:3420-3436` | If rects loaded: kept OSM = `!inTerrain \|\| overlaps rectBB+3` + all rectBBs; else OSM-only. Simpler than `mergeBlenderCollision` (no frontage-ghost/parcel drops `:2308-2315`) → guard set ≠ collision set ≠ pedside's union sweep set. |
| `bGrid` fill | `:3438` | `bGrid.add(centreX, centreY, bb)` — **centre-only insertion**: a footprint whose centre cell is outside the query box but whose edge is inside it is never tested (false pass). The defect this spec exists to kill. |
| Consumers | `findDowntown(bGrid)` `:3448` (def `:2857`, scans r=80, frontage <18 `:2867`); starter extras r=3.0 `:3512`; generic trees r=11 `:3737`; frontage trees r=9 `:3791` | All keep working untouched; none may be silently re-pointed at ClearGrid (§5). |
| Collider arrays | built `:3401-3411`; replaced by merge `:2325-2329` (def `:2260`, ghost drops `:2308-2315`); base tail replaced `:4565-4566` + pushes after `:4572` (def `rebuildBaseColliders :4557`) | Three replacement sites ClearGrid validity must survive (§3.5). No `collVersion` exists at this HEAD (grep: 0 hits) — collepoch is still spec-only. |
| Exact primitives | `pointInPoly :3808-3816`; `pushOut` inner loop `:3828-3836` (linear scan over all buildings `:3821`, bbox reject `:3824`) | Template for exact fallback. Do **not** call `pushOut` (displaces; linear; pedside §audit). |
| Ped block | `PED_OFFSET=3.2 :1906`; `buildPedPaths :1912-1932`; `pedPointAt :1934-1942`; offset `:1948-1949`; init side parity `:2009`; relocate no-clearance `:1964-1980`; `initPedestrians :1982` called `:1148` | No clearance anywhere today; side = birth parity for life. |
| Boot order | `buildWorld :7020` → `mergeBlenderCollision :7032` → `initPlayerVehicles :7057` → `initPedestrians :1148`; rects race `:7015-7016` (4 s → null) | A grid built inside `buildPedPaths` sees the post-merge set — pin this order (pedside Risk 4). If rects lose the race the set is OSM-only (2,557) and boot counts change silently → log source set (§7). |

## 2. Polygon set and sizes (measured this pass, shipped data)

| Set | n | Verts | Bbox w p50/p90/p99/max (m) | Bbox h p50/p90/p99/max (m) |
|---|---|---|---|---|
| OSM (`town.json`) | 2,557 | 21,276 | 14.9 / 26.3 / 49.0 / **264.2** | 14.5 / 25.7 / 57.3 / **183.8** |
| Blender rects | 2,439 | 10,283 | 5.2 / 15.2 / 34.0 / 68.4 | 5.3 / 15.0 / 33.7 / 65.2 |
| Union (pedside sweep superset) | 4,996 | 31,559 | 10.6 / 23.0 / 44.2 / 264.2 | 10.4 / 22.7 / 46.2 / 183.8 |
| Runtime post-merge (scorer's actual input) | ≈3,658–3,665 + ≤64 base tail | — | — | — |

Runtime n from guardcensus/spatialindex lanes (1,219–1,226 kept OSM after
≤7 ghost drops + 2,439 rects); not re-derived here — the slice must print
the real count (§7). The 264×184 m outlier is an outside-terrain parcel
kept by `mergeBlenderCollision:2319`; expanded insertion must handle it
uniformly (at cell 16 it spans ~190–234 cells depending on margin/
alignment — not a special case, §3.1).

## 3. Grid spec

### 3.1 Parameters (the decision, with derivation)

- **Cell = 16 m.** Derivation: (a) ≈5×`PED_OFFSET` (3.2 m) and ≈2.7× the
  scorer cap rMax = 6 m, so a 12 m-wide query square always touches ≤4
  cells (2×2) at rMax, ≤9 at the guard radii 9–11 m; (b) ≈1.5× the median
  union bbox (10.6×10.4 m) — median poly spans ~1–4 cells, p90 ~4–9;
  (c) measured candidate counts are flat between 8/12/16 (§3.4) while
  entries/occupied cells fall steeply with cell size. Cell 28 (existing
  grids) is rejected for clearance: square-mode candidates at ped points
  reach max 22 (vs 8 at cell 16) in dense downtown stacks.
- **Insertion margin = 0.45 m** into every overlapped cell (not centre).
  This is pedside's threshold and buys a second complete fast path:
  single-cell lookup is provably complete for the <0.45 m gate (proof
  §3.2), which is all placement rejection (`relocatePedestrian :1964`,
  ≤80 tries) needs. Larger radii come from the query square, *not* from
  inflating the margin (margin 6 at cell 16 costs 33,166 entries for a
  candidate mean of 0.12 vs 0.13 — measured wash, §3.4; margin 11 would
  cost 50,852 entries / 22,169 cells to serve guard radii in single-cell
  mode, vs 18,010 / 10,670 with margin 0.45 + square query).
- **Stored item = polygon index** into `town.buildings` (reads
  `town.buildingBB`, both already resident — zero polygon copying).
  Reuse precomputed `town.buildingBB` (`:3402-3411`, rebuilt by merge
  `:2329`/tail `:4566ff`); never recompute bboxes.
- **Hash collisions are safe.** `Grid._key :2636`
  (`i·73856093 + j·19349663`) may collide distinct cells → false
  candidates only, filtered by `bboxDist` + exact work; a true candidate
  is inserted under every overlapped cell's key, so collisions can never
  hide one (spatialindex §3.1 argument, cell-28 measured 0 collisions).

### 3.2 Completeness proof (no false negatives below rMax)

Claim: if a polygon's true signed distance from (x,y) is < rMax (outside:
edge distance < rMax; inside: any depth), `signedDistCapped(x,y,rMax)`
finds it as a candidate. Outside case: some polygon point q has
|pq| < rMax; q ∈ bbox ⊆ bbox+0.45, and q lies in the query square
(|dx|,|dy| < rMax) in a cell C; the polygon is inserted in C (its expanded
bbox overlaps C at q) and C is square-queried. ∎ Inside case: (x,y) is in
the query square and in the polygon's bbox, same argument. ∎ For outside
points `bboxDist ≤ polyDist` (superset bbox) — the basis of the safe
prefilter below (inside-bbox points are never prefiltered).
Single-cell 0.45 gate: polyDist < 0.45 ⇒ bboxDist < 0.45 ⇒ (x,y) inside
bbox+0.45 ⇒ its own cell holds the polygon. ∎ The query-time prefilter
prunes only outside-bbox candidates with `bboxDist ≥ best` (exact-safe,
§3.3 note 1) and never discards a true nearest.

### 3.3 Query API (spec only)

```js
// --- spec only: shared primitive (add to Grid class after :2642; semantics of add/forNear untouched) ---
addBB(bb, item, m) { // insert into every cell overlapped by bbox expanded by m
  const c = this.cell;
  const i0 = Math.floor((bb[0] - m) / c), i1 = Math.floor((bb[1] + m) / c);
  const j0 = Math.floor((bb[2] - m) / c), j1 = Math.floor((bb[3] + m) / c);
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
    const k = this._key(i, j);
    let a = this.cells.get(k);
    if (!a) { a = []; this.cells.set(k, a); }
    a.push(item);
  }
}

// --- spec only: build near ped block (:1906), from post-merge arrays ---
const CLEAR_CELL = 16, CLEAR_MARGIN = 0.45, CLEAR_RMAX = 6.0; // ped scorer cap (meanD cap, pedside §S1)
let clearGrid = null, clearSrc = null; // {buildings, bb, n} validity stamp (§3.5)
const clearStamp = new Int32Array(8192); let clearNonce = 0; // grown to n on rebuild
function buildClearanceGrid() {
  clearGrid = new Grid(CLEAR_CELL);
  for (let i = 0; i < town.buildings.length; i++)
    clearGrid.addBB(town.buildingBB[i], i, CLEAR_MARGIN);
  clearSrc = { buildings: town.buildings, bb: town.buildingBB, n: town.buildings.length };
  // log stats: {n, entries, occupiedCells, buildMs} -> window.__rsw.clearGridStats (§7)
}
function ensureClearanceGrid() { // lazy rebuild if arrays replaced/grew (3 sites, §1)
  if (!clearSrc || clearSrc.buildings !== town.buildings || clearSrc.bb !== town.buildingBB
      || clearSrc.n !== town.buildings.length) buildClearanceGrid();
}
// Exact signed distance capped at ±rMax. Template: pointInPoly :3808 + pushOut loop :3828-3836.
function signedDistCapped(x, y, rMax) {
  ensureClearanceGrid();
  if (++clearNonce === 2147483647) { clearStamp.fill(0); clearNonce = 1; }
  let best = rMax; // sentinel: ≥rMax outside, −rMax deep inside
  const c = CLEAR_CELL, i0 = Math.floor((x - rMax) / c), i1 = Math.floor((x + rMax) / c);
  const j0 = Math.floor((y - rMax) / c), j1 = Math.floor((y + rMax) / c);
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
    const a = clearGrid.cells.get(clearGrid._key(i, j)); if (!a) continue;
    for (const idx of a) {
      if (clearStamp[idx] === clearNonce) continue; clearStamp[idx] = clearNonce;
      const bb = town.buildingBB[idx];
      const bbd = bboxDist(bb, x, y);
      if (bbd > 0 && bbd >= best) continue; // outside bbox: signed >= bbd >= best, cannot win. bbd==0 (inside bbox) always exact-checked — its signed dist may be negative
      const pts = town.buildings[idx];
      let bd = Infinity;
      for (let e = 0; e < pts.length; e++) { /* min edge distance, pushOut :3828-3836 verbatim */ }
      const d = pointInPoly(x, y, pts) ? -Math.min(bd, rMax) : bd;
      if (d < best) best = d;
    }
  }
  return best;
}
// Fast gate for placement rejection (single cell, complete by §3.2): signedDistCapped(x,y,0.45) >= 0.45.
```

Notes: (1) the prefilter is only valid outside the bbox (`bbd > 0`):
inside-bbox points have bbd = 0 but possibly negative signed distance,
so they must always be exact-checked — dropping the `bbd > 0` clause
breaks min-tracking once `best` goes negative (overlapping polys).
Outside, signed = polyDist ≥ bbd, so `bbd ≥ best` prune is exact-safe. (2) Dedup stamp is an optimisation (duplicates only cost
time) but bounds exact-work counts in §7; nonce overflow is unreachable
at ≤400k boot queries + rare relocate calls, reset anyway. (3) No early
exit in v1: exact work is already ~0.02 polys/query (§3.4); an
early-exit below 0.45 for badLen marking is a safe later micro-opt
(a bad sample rejects its side regardless of exact min).

### 3.4 Measured sizing (this pass, offline sim over shipped data)

Queries: eligible ped roads (≥40 m, `:1916/:1925` exclusions), both sides
at ±3.2 m, every 10 m → **39,828 queries** (builder will use 1 m →
≈400k; candidate distribution per query is step-invariant along the same
lines). Candidates = unique indices returned; "exact" = bboxDist < 6.

| Cell / insertion | Entries (4,996 polys) | Entries/poly | Occupied cells | Cand. mean/p99/max @r6 | Exact mean/p99/max |
|---|---|---|---|---|---|
| **16 / +0.45, square query (chosen)** | **18,010** | 3.6 | **10,670** | **0.13 / 3 / 8** | **0.02 / 1 / 4** |
| 16 / +6.0, single-cell | 33,166 | 6.6 | 16,508 | 0.12 / 3 / 9 | 0.02 / 1 / 4 |
| 8 / +0.45, square query | 40,398 | 8.1 | 27,517 | 0.05 / 2 / 6 | 0.02 / 1 / 4 |
| 8 / +6.0, single-cell | 87,307 | 17.5 | 49,100 | 0.05 / 2 / 6 | 0.02 / 1 / 4 |
| 28 / +0.45, square query | 11,253 | 2.3 | 5,531 | 0.33 / 6 / 22 | 0.02 / 1 / 4 |
| 16 / +11.0, single-cell (guard-reject variant) | 50,852 | 10.2 | 22,169 | — | — |

Reading: most ped offset points are >6 m from any building (candidate
mean ≈0.1), so boot cost is dominated by cell lookups, not polygon work —
the grid is not the scorer's bottleneck (`pedPointAt`'s linear `cum[]`
scan per sample, pedside cost §S1, is). Cell 8 buys ~0.08 candidates/query
for 2.2× entries and 2.6× occupied cells over cell 16; cell 28 saves
entries but triples downtown worst-case candidates. Cell 16 is the knee.

### 3.5 Lifetime, validity, memory

- **Build once** inside/before pedside S1 scoring in `buildPedPaths`
  (post-merge order pinned §1); retain for placement rejection
  (init/relocate, rare). Per-frame calls: **zero**.
- **Validity without a new global counter:** stamp `{buildings ref,
  buildingBB ref, n}` at build; `ensureClearanceGrid()` rebuilds lazily
  on mismatch. This catches all three replacement sites in §1 (merge
  replaces both arrays `:2325-2326`; base rebuild replaces `:4565-4566`;
  appends change `n`). If collepoch's `collVersion` lands first (its
  spec forbids a second counter), prefer it and drop the ref stamp.
  Residual hole, accepted: in-place mutation of a polygon's points
  (no such site known at this HEAD; arrays are replaced, not edited).
- **Memory (upper bound, union 4,996):** 10,670 occupied cells × (Map
  entry + JS array overhead ~150–250 B) ≈ **1.6–2.7 MB**, plus 18,010
  stored indices (~0.15 MB as packed doubles) + 20 KB stamp. Post-merge
  (~3.66k polys) proportionally less (~1.2–2 MB class). Estimate only —
  the slice prints `entries`/`occupiedCells` and the boss recomputes
  (§7). Discarding after boot frees all of it; retaining costs the above
  for the session. The margin-6 single-cell variant would be ~1.8×
  entries / 1.55× cells for no measured benefit — rejected (§3.1).

### 3.6 Boot cost at 4,996 polys (arithmetic, no ms claim)

- Build: 4,996 `addBB` expansions = 18,010 Map pushes (union; ~13–18k
  post-merge, print actual). Trivial against the existing build.
- Scoring queries (pedside S1): ≈200,688 m eligible centreline × 2 sides
  at 1 m ≈ **400k queries**. Per query: ≤4 cell lookups (r6/cell16) +
  0.13 `bboxDist` + 0.02 exact polys (~6 edges avg union) ⇒ townwide
  ≈52k candidate checks, ≈8k exact polys, ≈50k edge-distance evals.
  Grid-attributable work is a small fraction of pedside's scorer estimate
  (20–80 ms desktop / 100–300 ms phone for the whole S1 pass); the proof
  bar (§7) requires the printed counters + wall time, not this estimate.

## 4. Reuse verdicts

| Consumer | Reuse? | Why / why not |
|---|---|---|
| Pedside S1 scorer + placement rejection | **Yes — primary** | This spec's design target. rMax 6 (scoring caps) + 0.45 gate (rejection). |
| Spatialindex `collGrid` (`pushOut`, spec-only sibling) | **Primitive only** | Share `Grid.addBB` (land once); keep separate instances — collGrid is cell 28, index-ordered for bit-identical push accumulation, version-lifetimed; ClearGrid is cell 16, min-distance, boot-lifetimed. Merging instances couples two proof bars; revisit only after both are green. |
| Guard census (S0, `SWARM3_…_guardcensus.md`) | **No for baseline; later exact-guard variant only** | Census must replicate legacy `bGrid`+`bboxDist` scan exactly (its §3.1/R4: widening the scan silently changes passFlags/P₅₇₂ and breaks pre/post comparison). ClearGrid differs in both axes — candidate set (expanded vs centre-only) and metric (polygon vs bbox distance ≥) — and in source set (post-merge vs pre-ghost-drop `:3434`). An exact-poly guard (r 9/11 via square query — cells ≤9, entries unchanged) is a legitimate *later* fix slice, but it re-baselines the census ×2 under its own slice; never swap engines mid-baseline. Note guard order of consumers also needs the grid built inside `buildWorld` (pre-merge set) for that variant — a different build site than pedside's. |
| Sightlines lane (`SWARM3_…_sightlines.md` S/M/L) | **Building inventory only** | Its L-slice offline audit could reuse this algorithm (Python port ~30 lines) to list *corner buildings* intersecting sight triangles (candidates near junction legs → segment/polygon tests owned by that lane). It does not solve placed occluders (trees/poles/fences exist only inside builders, no exported list), Blender-side guards (`_road_edge_dist` etc. are Python build-time), sight-triangle geometry, or heights/eye levels (grid is 2D). A future web runtime placement guard could consume the building term via `signedDistCapped`, nothing more. |

## 5. Slice order vs pedside

| Slice | Work | Gate |
|---|---|---|
| **CG0** | Land `Grid.addBB` only (shared with spatialindex; zero behaviour change) | Diff = one method; existing games untouched |
| **CG1** | ClearGrid build + `signedDistCapped` + `__rsw.clearGridStats` counters; synthetic fixtures (§7.1) | Fixtures green; stats printed (n/entries/occupied/buildMs) |
| **CG2 = pedside S1 wiring** | Score both sides through ClearGrid in `buildPedPaths`, per-path `side`, drop-neither, placement rejection via 0.45 gate | Sweep = 0 (§7.3); retained 417 townwide / 54 downtown expected |
| **CG3** | Equivalence + cost proof (§7.2/§7.4); phone boot-time check | Zero mismatches vs brute force; counters within bounds |
| **CG4 = pedside S2 re-score** | After bend blend lands, re-run scorer through runtime `pedPointAt` (grid unchanged — polygons are static; only queries re-run) | Sweep = 0 on smoothed curve (pedside §proof.1) |
| Later, separate | Exact-poly guard variant (census re-baseline) / sightline building inventory port | Own specs; not gated by pedside |

Explicitly not in any slice: per-frame ped clearance (pedside rejected
`pushOut`-for-peds; parametric positions overwrite pushes), margin-6
single-cell variant (measured wash, §3.4), retaining the grid past its
validity stamp without rebuild.

## 6. Top risks

1. **Wrong source set = silently wrong sides.** Built pre-merge (or after
   rects lose the 4 s race, `:7015-7016`) the grid scores OSM-only while
   rendering/collision use the merged set. Mitigation: build inside
   `buildPedPaths` as called today (post-merge `:7032` → `:1148` order
   pinned), log `{nPolys, rectsLoaded}` in stats; proof runs valid only
   with rects loaded (guardcensus validity gate pattern). Also: scorer
   input is post-merge (~3.66k) but the binding sweep is the 4,996 union
   (stricter superset, pedside §proof) — a dropped ghost footprint scored
   by the sweep but absent from the grid can only make the sweep *fail
   loudly*, never pass falsely; if that fires, treat as data-set
   decision for the boss, not a grid bug.
2. **Sentinel misread.** `signedDistCapped` returning +6 means "≥6", −6
   means "inside, depth ≥6" — callers must not average raw sentinels as
   exact distances. Pedside already caps meanD at 6 and ranks badLen
   first, so semantics match; state the cap in the function comment and
   assert it in fixtures (§7.1).
3. **S2 bend smoothing invalidates S1 scores** if the scorer samples raw
   offsets (smoothed chord cuts inside bends up to ~2 m at hairpins).
   Grid unaffected; mitigation is pedside's: score through runtime
   `pedPointAt`, re-run at CG4. A grid built once does not need rebuild.
4. **Stale retained grid** after base-tail/array replacement if validity
   stamp is skipped → placement rejection tests the wrong polygons
   (worst case: ped placed inside a player-built base wall footprint).
   Mitigation §3.5 ref+length stamp (or collepoch counter when it lands);
   proof §7.2 includes a mid-fixture array-replacement toggle.
5. **Hash-collision candidate blow-up downtown** at cell 16 (10,670
   occupied cells): collisions only add false candidates, but a dense
   cluster could inflate exact-fallback counts beyond sim p99. Proof bar
   asserts candidate p99/max at 1 m builder sampling, downtown included
   (§7.4) — if breached, fall to cell 12 table (§3.4) rather than
   redesigning.
6. **Phone boot time is the scorer's, not the grid's** — but it lands in
   the same load. If measured S1 wall >500 ms on device class, use
   pedside's 2 m builder sampling (proof sweep stays 0.5 m independent);
   grid query count halves with it, correctness fixtures unchanged.

## 7. Proof bar (sweep = 0 + cost — all binding unless marked)

1. **Synthetic fixtures (CG1):** (a) L-shaped polygon, point in the notch
   at polygon distance 1.0 m / bboxDist 0 → returns 1.0, not bad;
   (b) giant 264×184 m parcel, point 1 m inside its far edge → candidate
   found, signed < 0 (centre-only `bGrid` misses this — regression seed);
   (c) deep-inside centre of giant parcel → −rMax sentinel, documented;
   (d) empty-region point → +rMax; (e) boundary points at exactly
   0.45 m and 6.0 m. All pass.
2. **Brute-force equivalence (CG3):** every 10 m ped-offset query
   (39,828) + 50k uniform townwide points: `signedDistCapped(x,y,6)` vs
   brute force over the same polygon set (min over all polys, capped) —
   **zero mismatches** (abs diff < 1e-9 where |d| < 6; same ± sentinel
   class otherwise; same <0.45 classification always). Include one
   mid-run `town.buildings` replacement (merge-shaped + base-tail-shaped)
   → next query rebuilds (validity stamp exercised, rebuild counter +1).
3. **Static sweep = 0 (pedside §proof.1, CG2 + CG4):** independent
   script, 0.5 m steps, retained paths at stored side, signed distance
   to the **4,996 union**: 0 samples < 0.45 m. Print retained (≥8
   downtown required, 54 expected; 417 townwide expected) + dropped list
   (Turner Lane + service road @(4015,−3169) expected). Repeat after S2
   on the smoothed curve.
4. **Cost counters (CG3, printed to `__rsw.clearGridStats` + console):**
   `{cell:16, margin:0.45, nPolys, entries, occupiedCells, buildMs,
   queries, candMean/p99/max, exactMean/p99/max, rectsLoaded}`.
   Assert: entries ≤ 20,000 and occupied ≤ 12,000 (union sim 18,010 /
   10,670; post-merge expect less — breach = investigate source set);
   cand p99 ≤ 6, max ≤ 24; exact p99 ≤ 2 (all at rMax 6, 1 m builder
   sampling); grid buildMs reported (informational desktop; phone
   cold-load-to-title regression ≤10% vs pre-grid baseline, same device —
   desktop numbers supporting only). Steady-state: zero ClearGrid calls
   per frame outside init/relocate (counter assert over a 60 s soak).
5. **No-regression:** 8 peds active, relocate success within existing
   80-try budget, downtown pool 54 → 54, zero console errors; phone
   spot-check of US-72 opening view (pedside §proof.3) unchanged or
   improved.

---
Skipped: no code applied, no browser/device run (lane). Candidate/entry
counts are offline static simulation over shipped `town.json` +
`web/blender_buildings.json` (union upper bound 4,996; runtime post-merge
≈3.66k not re-derived — CG1's printed stats supersede §3.4 entries if
they differ >10%). Downtown anchor / builder sampling follow pedside.
Risk the user must know: **the grid guarantees no false negatives only
for the polygon set it was built from** — if rects lose the 4 s race or
ped init ever moves before `mergeBlenderCollision`, scores silently
describe a different town; the `nPolys`/`rectsLoaded` stats log (§7.4)
is the tripwire, and the union sweep (§7.3) stays binding.
