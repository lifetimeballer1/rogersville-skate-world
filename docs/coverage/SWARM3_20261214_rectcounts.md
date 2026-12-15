# SWARM3 rectcounts — DERIVED RECTS/GRID COUNT EXPECTATIONS spec (2026-12-14)

Scope: junction `rogersville-world` only. **Spec only: no code edits, no runs;
all snippets are proposed diffs, NOT applied.** HEAD `726782d` per brief,
corroborated by in-repo grep (`SWARM3_20261214_rectsgate.md:3-5`,
`SWARM3_20261214_guardcensus.md:3-4` both verified it this date; no git
command run this pass). Parent lanes: `SWARM3_20261214_rectsgate.md` (R1 lane:
its proposed `EXPECTED_RECTS_N=2439, EXPECTED_BGRID_N=3665` at `:74`), 
`SWARM3_20261214_guardcensus.md` (S0; its driver-side validity gate at
`:132-139` already recomputes offline and says "Never hardcode 3665").
This doc amends rectsgate G1/G2 **before they land**: no gate constants exist
in code today (grep `2439|3665|EXPECTED` over `web/game.js`: 0 hits).

## Verdict

**Replace rectsgate's magic constants with a self-derived predicate at the
same gate point (`web/game.js:3438`): expected counts are computed from the
loaded `rects` + `town.buildingBB` by an explicit kept-fold recount, and
validity = rects actually loaded (`rectsSource='loaded'`) + structurally
sound + derived-count equality. No `2439`/`3665`/`2557`/`1226` literal in
`web/game.js` ever.** Two folds must not be confused (the trap in the brief's
wording): the `bGrid` expectation simulates the ** `:3434` filter** (kept =
`!inTerrain || overlaps(rectBB+3)`, + all rects = 1226+2439=3665 at HEAD
data); the full `mergeBlenderCollision` fold (`:2315-2322`, frontage-ghost +
undrawn-parcel drops on top) predicts the *collision* set built later at
`:7032`, which is ≤7 smaller (`SWARM3_20261214_spatialindex.md:56-60`).
Deriving the `bGrid` expectation from the full merge rules would be wrong
by those ≤7 on every valid load — recreating rectsgate R1's permanent-
degraded loop in derived clothing. Honest limit, stated plainly: a
self-derived predicate detects *race loss, absence, malformation, and
fold incoherence*; it **cannot** detect a wrong-but-self-consistent served
pair (truncated rects, mixed generations), because the expectation moves
with the data. That detection stays driver-side (guardcensus §3.2 compares
probe counts against offline recomputation from committed files) and
hosting-side (cache pairing). The in-page gate trades rectsgate P4's
count-skew catch for regeneration-proofing: **regenerate both data files
consistently and the gate needs zero code change, forever.**

## Glossary (6)

| Term | Meaning here |
|---|---|
| Derived expectation | Count computed at runtime from the loaded arrays themselves: `expectedRectsN = rects.length` (when loaded), `expectedBGridN = keptDerivedN + rectsN`. A probe echo + consistency anchor, never a literal. |
| Kept-fold (bGrid) | The `:3434-3436` rule: keep OSM bbox iff outside terrain rect (`:3433`) or overlapping some rect bbox inflated by 3 m (`:3435`), then append every rect bbox. `keptDerivedN` recounts this fold explicitly. |
| Kept-fold (collision) | The fuller `mergeBlenderCollision:2291-2322` rule: same terrain/overlap keep, minus frontage ghosts (`:2308-2315`) and undrawn parcels (`:2312-2313`), plus all rects appended (`:2327-2330`). Predicts `town.buildings.length` post-merge; audit only. |
| Race-lost load | `rects` absent because the 4 s race (`:7015-7016`), a fetch error (`:6996`), or `file://` yielded `null`. The failure the gate exists to catch; distinguishable from count skew only via `rectsSource`. |
| Structural band | The extractor's existing sanity range 100–4000 rects (`tools/extract_blender_buildings.py:587-590`), reused as a generation-independent plausibility floor/ceiling — orders of magnitude wider than an exact count. |
| Served-vs-disk anchor | Driver-side check (guardcensus §3.2): probe `rectsN/bGridN` vs counts recomputed offline from committed `town.json` + `web/blender_buildings.json`. The only remaining wrong-generation catch; never moved in-page. |

## Count-derivation audit (HEAD `726782d`, `web/game.js` unless named)

| # | Site | Derivation fact |
|---|---|---|
| 1 | Rects fetch `:6994-6996` → race `:7015-7016` → handoff `:7018` | `rects = rectsData?.rects ?? null` shape: `rectsData.rects ? … : null`. **Edge:** `rects: []` is truthy in JS, so an empty served array reaches `buildWorld` as `rects=[]`, not `null` — presence checks alone pass it; the derived predicate must reject `rectsN=0` explicitly. Fetch-error/timeout/HTTP-error all collapse to `null`; `rectsSource` tag (rectsgate §Gate spec) remains required. |
| 2 | File shape `tools/extract_blender_buildings.py:601-603` | `web/blender_buildings.json` is exactly `{"rects": [...]}` — one key, no count/hash/generation field. There is nothing in the file to derive an expectation *from* except the array itself. Per-rect invariants the extractor enforces: ≥3 pts (`:162`, `:562`), area 12–3000 m² (`:56`), height 2.2–25 m (`:57`). |
| 3 | OSM set `:3401-3411` | `town.buildingBB` built from `data.buildings[].pts` (2557 at HEAD data). `osmN = town.buildingBB.length` — derived, never literal. |
| 4 | bGrid fold `:3419-3438` | `gridBBs` = OSM-as-is if `!rects` (`:3420`), else `filter(:3434-3435).concat(rectBBs)` (`:3436`); `bbOf` recomputed locally (`:3422-3431`, `rectBBs` const-scoped inside the `if` — **not in scope at `:3438`**, so a recount must either capture `keptDerivedN` inside the block or recompute `bbOf`); `inTerrain` rect (`:3433`) duplicates `mergeBlenderCollision:2272`. At HEAD: kept 1226 + rects 2439 = 3665 (`guardcensus:137-138`, `rectsgate:12-14`). |
| 5 | `mergeBlenderCollision:2260-2330` | Full fold: overlap test identical (`:2300-2301`, +3 m); keep iff `overlaps \|\| !terrain` (`:2319`) **minus** terrain frontage ghosts (`:2308-2311`, sigs `:2283-2289`) and undrawn parcels (`:2312-2313`: area ≥3000 ∧ >4× overlapping rect area ∧ nearest rect centre >15 m); drops exposed `:2324`; appends all rects `:2327-2330`. Extra drops vs bGrid fold: ≤7 (`spatialindex:58-59`: 4 effective frontage + 2 parcels + margin). Its kept count is a *different* derived number — usable only as a post-merge audit expectation (§Predicate spec, Stage 2). |
| 6 | Boot order `:7020` (sole `buildWorld` call), `:7032` (merge), `:7043` (title) | Gate decision must happen at `:3438` (before every `bGrid` consumer, rectsgate verdict). The collision fold cannot gate there — it predicts a set built after `buildWorld` returns. Stage 2 (§below) is probe-audit-only, after `:7032`. |
| 7 | Rectsgate constants (proposed, not landed) `:74,98,247,306-308` | `EXPECTED_RECTS_N/EXPECTED_BGRID_N`, `gateOk` equality, R1 stale-count risk, P7 constants audit. **This spec deletes all four** and redefines P4/P7 (§Proof bar). |
| 8 | Guardcensus driver gate `:132-139` | Already derived driver-side: recompute offline per HEAD/data, "Never hardcode 3665". This spec aligns the in-page gate with that discipline instead of contradicting it from inside the same repo. |

## Predicate spec (proposed diffs, NOT applied)

### P-bGrid — gate predicate at `:3438` (replaces rectsgate `:74,:98`)

```js
// No expected-count literals: expectations derive from the loaded arrays.
// Structural checks reuse extractor invariants (>=3 pts per rect,
// finite bbox) and its 100..4000 plausibility band (extract_*.py:587).
let keptDerivedN = 0, rectsStructOk = true;
if (rects) {
  const rectBBs2 = rects.map(bbOf);            // bbOf already defined :3422
  for (const p of rects) if (!Array.isArray(p) || p.length < 3) rectsStructOk = false;
  for (const b of rectBBs2) if (!b.every(Number.isFinite) || b[1] < b[0] || b[3] < b[2]) rectsStructOk = false;
  keptDerivedN = town.buildingBB.reduce((n, bb) =>
    n + (!inTerrain(bb) || rectBBs2.some(b =>
      b[0] <= bb[1] + 3 && b[1] >= bb[0] - 3 && b[2] <= bb[3] + 3 && b[3] >= bb[2] - 3) ? 1 : 0), 0);
}
const expectedRectsN = rects ? rects.length : 0;
const expectedBGridN = rects ? keptDerivedN + expectedRectsN : town.buildingBB.length;
const bandOk = expectedRectsN >= 100 && expectedRectsN <= 4000;
const derivedOk = gridBBs.length === expectedBGridN;
const gateOk = rectsSource === 'loaded' && !!rects && expectedRectsN > 0
  && rectsStructOk && bandOk && derivedOk;
```

Placement/scope notes for the applier: (a) `bbOf`/`inTerrain` are defined
inside the `if (rects)` block at `:3422,:3433` — the recount snippet must
live **inside that block** (or hoist both helpers above `:3421`; hoisting
is the cleaner diff and also serves Stage 2). (b) `rectsSource` is the
rectsgate module-scope tag, snapshotted at gate time, never re-read.
(c) Cost: the recount is a second O(osmN·rectsN) worst-case pass
(2557×2439 ≈ 6.2M bbox tests, `.some` short-circuits in practice) — the
existing filter already pays it once. Zero-cost alternative: count
`keptDerivedN` inside the existing `:3434` filter callback and compare
`gridBBs.length` against `kept+rectsN` (catches branch/concat bugs, not
predicate bugs). **Recommendation: single-pass counter** (ponytail: no
second scan on the phone boot path); predicate correctness itself is
covered offline by the guardcensus Python replica, which is the
independent implementation. If the boss wants in-page independence,
the double-fold above is the priced option — decide once, not per-lane.

Failure `reason` (probe + panel, first match wins): `race-lost`
(`rectsSource!=='loaded'` or `!rects`) → `empty` (`rectsN=0`, incl. the
`:7018` `[]` edge) → `malformed` (`!rectsStructOk`) → `band` (`!bandOk`)
→ `derived-mismatch` (`!derivedOk`: code/fold incoherence, not data).
Reload-once + degraded-proceed semantics, markers, sentinel at `:7020`,
and panel text are **unchanged from rectsgate** (§Reload semantics,
§User-visible state there) — only `gateOk`'s definition and the probe
fields change.

### Stage 2 — collision audit (probe only, after `:7032`)

```js
// After mergeBlenderCollision(rects) at :7032. Audit only: never reloads
// (placements already used bGrid; a mismatch here means the two folds'
// code drifted apart — a release bug, surfaced in probe for tests).
window.__rsw.rectsGate.expectedCollisionN = /* keptCollision + rectsN,
  keptCollision simulated from :2291-2322 incl. ghost/parcel drops */;
window.__rsw.rectsGate.actualCollisionN = town.buildings.length;
window.__rsw.rectsGate.collisionDroppedN = window.__rsw.collisionDropped.length;
window.__rsw.rectsGate.collisionOk =
  window.__rsw.rectsGate.actualCollisionN === window.__rsw.rectsGate.expectedCollisionN
  && (expectedBGridN - expectedCollisionN) === collisionDroppedN;
```

Invariant being audited: `expectedBGridN − expectedCollisionN ===
collisionDroppedN` (≤7 at HEAD data). If a future edit touches one fold
and not the other, this fires in tests/probe instead of silently changing
guard semantics.

### Probe fields (replaces rectsgate §Probe exposure table)

`window.__rsw.rectsGate`, set at fetch start (`status:'pending'`) and
snapshotted at `:3438`:

| Field | Type | Meaning |
|---|---|---|
| `status` | `'pending'\|'valid'\|'reload-pending'\|'degraded'` | Unchanged from rectsgate. |
| `reason` | string \| null | First-match failure above; `null` when valid. New. |
| `rectsSource` | `'loaded'\|'fetch-error'\|'timeout'` | Unchanged. The race-lost discriminator. |
| `rectsN` / `expectedRectsN` | number | **Same derived value** (`rects.length` or 0) — kept as two fields only for probe-shape compatibility with rectsgate/G1 drafts; driver compares `rectsN` against the served file it fetches itself. |
| `osmN` | number | `town.buildingBB.length` at gate time (pre-merge set). |
| `keptDerivedN` | number | bGrid-fold recount (1226 at HEAD data). New — the regeneration-visible number. |
| `bGridN` / `expectedBGridN` | number | Actual `gridBBs.length` / `keptDerivedN+rectsN`. Was `3665` vs constant; now actual vs derived (3665 at HEAD data). |
| `bandOk`, `derivedOk`, `rectsStructOk` | boolean | Predicate conjuncts, individually probe-visible. New. |
| `keptRatio` | number | `keptDerivedN / max(1,osmN)` (0.479 at HEAD). No threshold — a drift *signal* for regenerated data (see Risks), never a gate term until measured across ≥2 generations. |
| `expectedCollisionN`, `actualCollisionN`, `collisionDroppedN`, `collisionOk` | number/boolean | Stage-2 audit, filled after `:7032`. New. |

`__rsw.rectsLoaded` stays a **number** = `rectsN` (rectsgate compat).
`__rsw.guardCensus` freeze rules unchanged (rectsgate §Probe exposure):
`complete:true` never accepted with `status='degraded'`; abort skeleton
before reload carries `{rectsSource, rectsN, osmN, keptDerivedN,
bGridN, expectedBGridN, reason}`.

### Regeneration-drift behaviour (the point of this lane)

| Drift case | Magic-constant gate (rectsgate as drafted) | Derived gate (this spec) |
|---|---|---|
| Both files regenerated consistently | **Permanently invalid** until code edit (R1 `:247`): +1 wasted reload per load, degraded forever, census never valid | Valid automatically; probe numbers move (`keptDerivedN`, `bGridN`) and the move is visible in `keptRatio`/probe diffs |
| Only `blender_buildings.json` regenerated | Invalid (count mismatch) then degraded | Valid iff self-consistent vs town; kept fold shifts accordingly. Pairing correctness = driver served-vs-disk anchor |
| Only `town.json` regenerated | Invalid then degraded | Same as above, mirrored |
| Rects truncated (e.g. 2439→500), source `loaded` | Invalid → reload → degraded, reason visible (rectsgate P4) | **Valid in-page (blind spot)** — band passes (≥100), fold self-consistent; `keptRatio` collapses (signal). Driver anchor must discard the census |
| `rects: []` served | Invalid (count ≠2439) | Invalid (`empty`); explicit `rectsN>0` conjunct required because `:7018` passes `[]` through |
| Race lost / fetch error / `file://` | Invalid → reload-once → degraded | Identical (`race-lost`) — this is the case both gates actually exist for |

## Top risks

| # | Risk | Mitigation |
|---|---|---|
| RD-R1 | **Self-derived tautology / blind spot.** Wrong-but-plausible data (truncated rects, mixed-generation pair) passes in-page; the gate can no longer tell the player anything is wrong, and a naive consumer could treat `status='valid'` as census-grade proof. | `valid` means *race-won + coherent*, documented as such; census validity remains guardcensus's driver-side served-vs-disk recomputation (§3.2(4)), which this spec does not weaken. `keptRatio` probe field makes truncation visible to a human/driver comparing generations. Never let F1/S0 consume `status` alone (rectsgate freeze rule (1) stands). |
| RD-R2 | **Wrong fold simulated.** Deriving `expectedBGridN` from the full `mergeBlenderCollision` rules (`:2315`) understates by the ≤7 ghost/parcel drops → every valid load invalid → the exact permanent-degraded loop this lane exists to kill. | §Verdict + audit row 5 pin the two folds apart by line; Stage-2 audit exists precisely to catch fold drift between them. Applier greps both predicates before landing. |
| RD-R3 | **Double-fold cost on phone boot.** A full independent recount doubles the O(osmN·rectsN) filter on the primary test device. | Recommended single-pass counter (zero extra scans); double-fold priced at ≈6.2M short-circuiting bbox tests once per load if independence is wanted. Either way: one-time boot cost, no per-frame cost. |
| RD-R4 | **Band staleness (100–4000).** Reused from the extractor (`:587`), but a future town >4000 rects (1.64× HEAD) breaches it and reintroduces a stale gate — wider slack than an exact count, not immunity. | Breach is probe-visible as `reason='band'` distinct from `race-lost`; band lives in one named constant beside the predicate with a recompute comment; treated as a data-release bug when `rectsSource='loaded'` (rectsgate R1 discipline, kept). |
| RD-R5 | **`[]`/malformed rects slip past presence.** `:7018` truthiness passes `[]`; an empty-pts rect yields `bbOf` infinities (`:3422-3430` min/max over nothing) that could pollute the fold instead of failing it. | `rectsN>0` + per-rect ≥3pts/finite-bbox conjuncts (§Predicate) with `reason='empty'/'malformed'`. |
| RD-R6 | **Probe-shapecompat trap.** Keeping `expectedRectsN` as a field name invites a future reader (or driver) to treat it as an expectation sourced from code. | Field comment + glossary: it is an echo of `rects.length`; the driver's expectation comes from its own fetch/offline files, never from this field. |

## Slice order vs rectsgate G1/G2

Amendment, not a parallel lane: **R1a/R1b replace rectsgate G1/G2 in place**
(same gate point `:3438`, same sentinel `:7020`, same markers/panel/freeze
rules — only the predicate definition, probe fields, and proof items
P4/P7 change). If G1 has already landed with constants by the time this is
picked up, R1b's first commit simply deletes `EXPECTED_*` and swaps
`gateOk`; no other rectsgate machinery churns.

| Slice | Work | Exit evidence |
|---|---|---|
| **R1a stash+exposure** | `rectsSource` tag + pending probe at `:6994`; derived recount (single-pass counter) at `:3438` + full probe snapshot (§Probe fields); panel element + `setLoadStatus`. **No abort yet** — `status` reports only. Also S0's `fcMeta` source (guardcensus §3.1b), now including `keptDerivedN`. | Valid-data boot probe: `rectsN`==served length, `keptDerivedN=1226`, `expectedBGridN=bGridN=3665` **at HEAD data** (test-side values, not code); race-loss boot shows `status='invalid'` + `reason='race-lost'` dry-run; grep: zero `2439\|3665\|EXPECTED` in `web/game.js`. |
| **R1b reload-once** | Abort block + `:7020` sentinel + retry markers + abort skeleton, gated on the derived predicate. Stage-2 collision audit after `:7032` (probe only). | Proof bar RD1–RD3, RD6–RD8. |
| **S0a probe** | Guardcensus §3.1 (a,c,d); freeze gated on gate status per rectsgate rule (1). `fcMeta` gains `keptDerivedN/expectedBGridN` from R1a's snapshot — one stash, written once. | Guardcensus §5 S0a exit; freeze never `complete:true` on `degraded`. |
| **S0b calibration** | Guardcensus §3.2/§3.4 (LCG draw-count, stations 421/75). **Driver amendment:** §3.2(4) recomputation now compares offline-from-disk counts against probe `rectsN/bGridN/keptDerivedN` — this comparison is the served-vs-disk anchor and is mandatory, not optional. | Assertions pass; a served≠disk fixture is discarded by the driver (RD5). |
| **S0c census ×2** | Two valid fresh-load runs, hash-equal. **Gate: no F1 before this exits** (unchanged). | Guardcensus proof bar (all 6). |
| **F1 / S1–S2** | Parent frontguard lane; gate + probe stay permanently inert on the valid path. | Per guardcensus §5. |

Why still gate-before-S0: unchanged from rectsgate (same stash line,
player-facing race fix shouldn't wait on the harness; S0 driver protocol
amended once). Perishability guard unchanged: R1a/R1b touch neither F1
site (`:2754,:3775`) and change nothing on the valid path except probe
writes; R1a/R1b must never land interleaved with F1. One change vs
rectsgate: **P7 (constants audit) is deleted** — its job (re-derive at
landing HEAD) is replaced by RD1's test-side HEAD values + RD4's
regeneration fixture, which is a stronger guarantee.

## Proof bar (done = all of)

All on http(s) (never `file://`), phone Safari primary, desktop/headless
supporting. Observables: `__rsw.rectsGate`, `__rsw.rectsLoaded`,
`__rsw.guardCensus` (post-S0a), `#load-status`, load counter (driver).

1. **RD1 valid path unchanged:** unthrottled load → `status='valid'`,
   `reason=null`, `rectsN`==served length (driver-fetched),
   `keptDerivedN=1226`, `expectedBGridN=bGridN=3665` at HEAD data;
   zero placement/anchor diff vs pre-gate HEAD.
2. **RD2 timeout path:** rects delayed >4 s past town → `reload-pending`
   + abort skeleton, exactly one reload, second load `valid`; loads=2.
   (Rectsgate P2, unchanged.)
3. **RD3 fetch-error path:** rects 404 → one reload → `degraded`,
   `reason='race-lost'`, `rectsSource='fetch-error'`, panel text
   visible, playable; **no second reload**, loads=2. (Rectsgate P3.)
4. **RD4 regeneration fixture (replaces rectsgate P4+P7):** serve a
   *consistent synthetic pair* with different counts (e.g. rects file
   sliced/extended to N≠2439 against the same town) → in-page
   `status='valid'`, probe `rectsN=N`, `keptDerivedN` matches the
   offline Python replica over the same served pair; zero code edits.
   A magic-constant gate fails this by construction — that is the point.
   Plus: grep `2439|3665|2557|1226|EXPECTED` in `web/game.js` = 0 hits.
5. **RD5 truncation honesty (replaces rectsgate P4's in-page catch):**
   serve rects truncated to 500, source `loaded` → in-page `valid`
   (documented blind spot), `keptRatio` visibly collapsed; **driver**
   served-vs-disk comparison discards the run. Assert both halves —
   if in-page ever claims to catch this, the test is wrong, fix the test.
6. **RD6 empty/malformed paths:** `rects: []` → `reason='empty'` →
   reload-once → `degraded`, loads=2; a rect with <3 pts or non-finite
   coord → `reason='malformed'`, same reload/degrade arc.
7. **RD7 storage-denied:** private mode / storage throwing → `?rectsRetry=1`
   alone prevents looping; invalid boot ends degraded, loads=2.
   (Rectsgate P5, unchanged.)
8. **RD8 Stage-2 audit:** valid path post-`:7032` →
   `actualCollisionN === expectedCollisionN` and
   `expectedBGridN − expectedCollisionN === collisionDroppedN` (≤7 at
   HEAD); zero console errors on valid + degraded paths; `file://`
   boot behaviour unchanged from HEAD.

> Skipped: browser run, code edits, any git command (brief: cloud/light,
> read/grep only). Diff snippets NOT applied. Verified this pass: no
> count constants in `web/game.js` today (grep 0 hits); rectsgate's
> proposed constants/gateOk/R1/P7 at `SWARM3_20261214_rectsgate.md:74,98,
> 247,306-308`; bGrid fold `:3434-3436` vs collision fold `:2315-2330`
> line-pinned above; HEAD counts 2439/2557/1226→3665 taken from
> guardcensus `:137-138` + rectsgate `:12-14` offline recomputations
> (not re-run here). Risk the implementer must know: **the derived gate
> deliberately gives up in-page wrong-generation detection — `valid`
> means "rects arrived and folded coherently", and census-grade validity
> is only ever the driver's served-vs-disk recomputation; simulating
> the wrong fold (full merge rules for `bGridN`) recreates the
> permanent-degraded loop this lane removes.**
