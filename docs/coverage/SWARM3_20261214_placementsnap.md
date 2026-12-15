# SWARM3 2026-12-14 — Placement snapshot identity test design (diff-ready, NOT applied)

Scope: junction `rogersville-world` only, game HEAD `726782d` (verified this
pass: `git rev-parse --short HEAD` = `726782d`). `web/game.js` read-only
(cloud/light lane: no code edits, no browser). This designs the proof leg
named in the collgrid lane (`SWARM3_20261214_collgrid.md` §5 Leg 2) and the
binding check in gridregress (`SWARM3_20261214_gridregress.md` §7.3):
**byte-identical placement snapshot (`town.spawn`, `grindSpots`, end-of-build
`seedState`, pre-merge lengths) between HEAD-baseline and candidate, in the
rects-loaded branch** — the tripwire that catches a shared-`bGrid` `addBB`
leak (spawn-anchor shift via `findDowntown` multiplicity, RNG cascade via
stricter `clearOfBuildings`). **No diff in this doc is applied.**

## Verdict: **FEASIBLE WITH ONE INERT STASH; UNPROVABLE FROM TODAY'S PROBE ALONE**

- Today's `__rsw` surface exposes `spawn` (via live `town`) and `grindSpots`
  post-load, but **`seedState`, the rects branch, and pre-merge lengths are
  unobservable after `buildWorld` returns** (§1). A post-hoc reconstruction
  from `__rsw.town` reads the *post-merge* arrays (`mergeBlenderCollision`
  `:7032`) — a different set — so the identity claim cannot be tested
  without an in-scope capture. This is a measurement gap, not a code defect.
- Fix is one read-only stash just before `return {cx, cy}` (`:3803`) writing
  a canonical JSON **string** to `__rsw.placementSnapshot` (§2): no `rnd()`,
  no `forNear`, no mutation — placement-neutral by construction, asserted
  statically (pytest tripwire, §4) and by the baseline-baseline leg (§5).
- Capture protocol (§3): fresh browser context per run, http(s) serving,
  rects-loaded gate recomputed from the served data files (never hardcoded
  `2439`/`3665`), invalid runs discarded-and-retried, never compared.
  Comparison is whole-string byte equality in one engine, per-field hashes
  for localization (§3.3–3.4).
- Slice order (§6): stash slice **P0 lands first, alone** (before epoch S1);
  S1 re-verified against the snapshot informationally; S2a (separate-index
  `collGrid`) is **blocked from S2b** on a snapshot diff; deliberate shared
  `bGrid` migration (slice M) reuses the harness in diff-report mode.

## Glossary (6)

| Term | Meaning |
|---|---|
| Placement snapshot | Canonical JSON string captured inside `buildWorld` at `:3803` (§2): branch counts, spawn, `grindSpots`, end-of-build `seedState`. The string *is* the deep copy; nothing is reconstructed post-hoc. |
| Valid run | Fresh-context load whose snapshot passes the rects gate (`rectsN`/`gridBBsN` equal driver-recomputed expectations from the served bytes). Anything else is invalid — discarded, retried, never diffed. |
| Fresh context | New browser context/page per capture: `__rsw` recreated (`:271`), `seedState` re-initialised to 1 (`:2627`), no storage/cache carry-over. |
| Canonical string | `JSON.stringify` of the §2 literal in fixed key order, arrays in insertion order. Same-engine byte identity is the claim; no epsilon anywhere. |
| First divergence | Earliest field/stage where baseline and candidate differ, ordered by the causal chain in §3.4 (branch → spawn → grindSpots → seedState). Localization output, not just PASS/FAIL. |
| Negative control | Deliberate throwaway shared-`bGrid` `addBB` change the harness **must** FAIL with localized divergence (§5.5). Proves the test can catch the leak it exists for. |

## 1. Current probe audit at `726782d` (grep/read-exhaustive over `web/`)

`window.__rsw` begins as `{renderer, scene, camera}` (`web/game.js:271`).
Placement-relevant exposure today:

| Field | Exposed today? | Site / shape | Post-load readable? |
|---|---|---|---|
| `town.spawn` | **Yes, indirectly** — live `town` object via `Object.assign(__rsw, {player, town, …})` `:2436-2439`; `town` literal `:2420` | `{x, y, h, count}` from `findDowntown` `:2871`, assigned `town.spawn = anchor` `:3449` | Yes — spawn never mutated after `:3449`. `count` (`bestCount`, `:2861`) rides along: the multiplicity-sensitive value itself |
| `grindSpots` | **Yes** — live array reference `Object.assign(__rsw, {…, grindSpots})` `:5381` | `const grindSpots = []` `:2443`; cleared `:3357`; starter pushes `:3515-3519` (`{x,y,ang,dx,dy,len:4.0,lift:0.47}`), shopfront pushes `:3681-3685` (same shape) | Yes — only two push sites in the file, both inside `buildWorld` (`:3356-3804`); stable after return. Order = starter spots then per-building shopfronts: insertion order is part of the claim |
| `seedState` | **No — nowhere in `web/`** (grep `seedState`: only `:2627` decl, `:2629-2630` LCG body) | `let seedState = 1` `:2627`; `rnd()` LCG `:2628-2631`, **never reset** | **No.** Module-scoped `let`, unreachable from any probe/driver. This is the single missing field that turns guards into a fingerprint |
| Pre-merge lengths (`town.buildings/buildingBB` as filled `:3401-3411`) | **No (not recoverable)** | Fill `:3401` (`buildings.map(rec=>rec.pts)`, OSM set) + BB map `:3402-3411` | **No.** Post-load `__rsw.town.buildings` is the *post-merge* set: `mergeBlenderCollision` replaces both arrays `:2325-2326` + rect pushes `:2327-2330`, invoked at `:7032` after `buildWorld` `:7020`; base tail pushes later (`rebuildBaseColliders`, `:4560-4561` per collepoch §1.3). Reading lengths after load measures merge+tail, not placement input |
| Rects branch (`rects`, `gridBBs`) | **No — no gate probe ships at HEAD** (grep `rectsLoaded\|EXPECTED_RECTS\|placementSnapshot` over `web/`: 0 hits; rectsgate spec proposes the surface, unlanded) | `rects` param `:3356`; branch `if (rects)` `:3421-3437`; `gridBBs` local `:3420`; both discarded at `return {cx, cy}` `:3803` | **No.** Fetch `web/blender_buildings.json` `:6994-6996` (catch → `null`), raced against a 4000 ms timeout `:7015-7016`, `null` ⇒ OSM-only town `:7018`. Which branch ran is invisible post-hoc |
| `bGrid`/`rGrid` contents | No | `const` locals `:3419`/`:3439`, centre-only fills `:3438`/`:3443` | No — die with scope. By design (§2 of gridregress); snapshot fingerprints their *effects*, not their cells |

Seed-discipline facts the snapshot relies on (all verified this pass):
`rnd()` has exactly 11 call sites, **all inside `buildWorld`** —
shopfront bench/rail gates `:3672, :3676, :3679`; roadside-tree skip/offset/
scale/kind `:3734, :3735, :3738, :3739`; downtown sign skip/side `:3754,
:3761`; US-72 tree scale `:3792`. Nothing before `buildWorld` draws, so
entry `seedState` at `:3356` is deterministically 1. `Math.random` appears
once (`grassTexture` `:2590-2592`, called `:3372`) — it feeds texture noise
only, never a placement decision, and never `seedState`; it is excluded
from the snapshot by construction. End-of-build `seedState` is therefore a
pure fingerprint of every guard decision + draw taken inside the build:
any flipped `clearOfBuildings` (`:3512` r=3.0, `:3737` r=11, `:3791` r=9)
skips/adds post-guard draws (`:3738-3739`, `:3792`) and changes it.

## 2. Snapshot spec (diff-ready; NOT applied)

### 2.1 Tier 1 — the gate (binding; exactly these fields, this order)

Placed **inside `buildWorld`, immediately before `return {cx, cy}` (`:3803`)**.
It only reads in-scope locals (`rects`, `gridBBs`, `town`, `grindSpots`,
`seedState` — all live in this scope) and writes one string:

```js
// --- spec only: placement-snapshot stash (P0); sits just before return :3803 ---
window.__rsw.placementSnapshot = JSON.stringify({
  v: 1,
  rectsN: rects ? rects.length : null,              // branch discriminator; null = OSM-only (invalid run, §3.2)
  gridBBsN: gridBBs.length,                          // bGrid fill count: 3665 valid / 2557 OSM-only at HEAD data (recompute, never hardcode)
  osmN: town.buildings.length,                       // PRE-merge (mergeBlenderCollision runs later, :7032)
  buildingBBPreMergeN: town.buildingBB.length,       // paired-invariant half; must equal osmN
  spawn: town.spawn ? [town.spawn.x, town.spawn.y, town.spawn.h, town.spawn.count] : null,
  grindSpots: grindSpots.map(s => [s.x, s.y, s.ang, s.dx, s.dy, s.len, s.lift]),
  seedState: seedState,                              // fingerprint of the full rnd() draw sequence
});
```

Design choices, pinned:

- **String, not object.** Capture-time deep copy: later mutation of the live
  `grindSpots` array or `town` object cannot rewrite history, and the driver
  `JSON.parse`s it for localization (§3.4). Collgrid §5's object form works
  identically in-scene; the string form additionally survives a driver that
  can only read serializable probe values.
- **Arrays, not objects, for `spawn`/`grindSpots` rows.** Fixed positional
  shape: no key-order or key-name drift surface; `dx,dy` kept despite being
  `cos/sin(ang)`-derived — a mutation that desyncs them is exactly the class
  of leak this catches.
- **No Paint buffers, no `signSpots`, no tree lists.** They are discarded
  locals, huge, and downstream of the same decisions; `seedState` + spawn +
  grindSpots fingerprint the decision sequence itself (§1). (Tree *positions*
  are implied: same guards + same draw sequence + same data ⇒ same stations.)
- **No `rnd()`/`forNear` call in the stash.** `grindSpots.map` and property
  reads only. The pytest tripwire (§4) asserts this mechanically.
- Expected values at HEAD data, for the implementer's sanity check only:
  `rectsN=2439`, `gridBBsN=3665`, `osmN=2557` (rectsgate/guardcensus offline
  recomputation: 2557 OSM, 1226 kept + 2439 rects = 3665). **The harness
  recomputes these from the served files at run start (§3.2) — literals in
  this doc are documentation, never test constants** (rectcounts lesson:
  hardcoded counts rot at the next data regeneration).

### 2.2 Tier 2 — localization checkpoints (throwaway, only on Tier-1 failure)

If Tier 1 diverges, re-run both trees with staged stashes (same read-only
rule) at segment boundaries: after `town.spawn` assignment (`:3449`), after
the starter-extras block (`:3523`), after the building loop (`:3705`), after
the generic-tree loop (`:3748`), after the US-72 loop (`:3794`) — each
`{stage, seedState, grindSpotsN, spawnCount}`. First divergent stage names
the loop segment; within it, first-divergent `grindSpots` index or the
`seedState` delta pattern (§3.4) names the decision class. Tier 2 never
ships; it exists so a FAIL report reads "US-72 tree loop, scale draw" rather
than "somewhere in a 450-line function".

## 3. Capture protocol

### 3.1 Fresh contexts, pinned environment

- One **fresh browser context per capture** (baseline and candidate alike):
  new page, isolated storage, cache disabled or bypassed. Rationale beyond
  `seedState` reset: `__rsw` is recreated at `:271` per load, and a warm
  cache serving candidate `game.js` against baseline data (or vice versa)
  is a silent invalid pair. Serve baseline and candidate from **separate
  origins/ports** (two checkouts or a branch-switching static server), same
  browser binary + version for both — `Math.atan2`/`Math.hypot` results are
  engine/libm-defined at the last ulp, and byte identity is claimed **within
  one engine**, never across browsers (§5, R2).
- Serve over **http(s) localhost** (the game fetches `town.json` `:7011` and
  `web/blender_buildings.json` `:6994`; `file://` cannot boot — pre-existing,
  unchanged by this test). Log SHA-256 of both served data files per run;
  a data-byte mismatch between pair members invalidates the comparison
  before any diffing.
- Poll `window.__rsw?.placementSnapshot` (≤60 s, 250 ms) — the stash is set
  synchronously inside `buildWorld` before return, so presence = build
  complete for snapshot purposes; do not wait for GLB/title state (async
  map load `:2347` and instancing `:2366ff` are downstream and snapshot-
  irrelevant). Treat a destroyed context mid-poll (any future reload-once
  gate, rectsgate G2) as an attempt sub-step, per rectsgate's poll amendment.

### 3.2 Rects-loaded gate (validity before comparison)

The 4000 ms race (`:7015-7016`) makes branch selection wall-clock dependent:
a slow first load legitimately builds the OSM-only town, whose spawn anchor
and guard set differ *by design* (`:3413-3418`). Therefore:

1. Before any capture, the harness **recomputes expectations offline from
   the served bytes** (Python replica of `:3434-3436`: kept-OSM filter
   `!inTerrain || overlaps(rectBB+3)`, plus all rects) → `expectedRectsN`,
   `expectedGridBBsN`, `expectedOsmN`.
2. A capture is **valid** iff `rectsN === expectedRectsN &&
   gridBBsN === expectedGridBBsN && buildingBBPreMergeN === osmN ===
   expectedOsmN && spawn !== null`. Valid ⇒ proceed. Invalid ⇒ run is
   **discarded and retried in a fresh context** (bounded retries, e.g. 3;
   persistent invalid = environment/data bug to report, never a FAIL
   against the candidate and never a comparison).
3. Only valid captures enter comparison. The OSM-only branch is out of
   scope for this gate: it is a different town, and identity there proves
   nothing about the rects-loaded path collgrid/gridregress constrain.
   (If the rectsgate slice lands first, its `rectsGate.status` may replace
   step 2's predicate — driver recomputation remains the source of truth,
   per rectsgate §Probe exposure.)

### 3.3 Comparison and hashing

- **Gate: whole canonical-string byte equality** between the valid baseline
  capture and the valid candidate capture, plus SHA-256 (driver-side,
  Python `hashlib` over the UTF-8 string) printed for both. No golden-file
  hash in the repo: a committed golden rots at every `town.json`
  regeneration and needs a re-baseline ritual; the pairwise protocol at
  gate time (collgrid's HEAD-baseline-vs-candidate run) cannot rot. A
  golden hash is acceptable only as an *additional* drift alarm, never as
  the gate.
- **No float epsilon, anywhere.** Spawn `x,y` are data road points,
  `grindSpots` geometry is `anchor ± offsets·sin/cos(h)`, `h` is `atan2` —
  all deterministic same-engine. An epsilon would mask a small anchor move,
  which is precisely the failure class under test.
- **Baseline-baseline first:** two fresh-context captures of the *same*
  tree must be byte-identical before the candidate is judged. A
  baseline-baseline diff = harness/environment nondeterminism (invalid
  harness run, investigate — usual suspect: rects race leaking past the
  gate, or cache skew). This leg costs one extra load and is what makes a
  later "identical" meaningful.

### 3.4 Failure localization (reading a diff)

Driver parses both strings and reports per-field hashes + first divergence,
in causal order:

| Divergent field | Meaning | First suspects |
|---|---|---|
| `rectsN`/`gridBBsN`/`osmN` only | Branch/data change, not placement leak — **invalid pairing**, not a candidate FAIL | Rects race past gate; data bytes differ between origins; filter at `:3434-3436` touched |
| `spawn` (esp. `count`, or `x,y` moved) | `findDowntown` argmax/bestCount shifted — the C2 multiplicity signature (gridregress R1) | Shared-instance `addBB` on `bGrid`; any `forNear` change in `findDowntown` (`:2860`) |
| `grindSpots[i]`, `i` small (starter block) | Starter extras admitted different spots — C1a (`:3512`, r=3.0) or anchor-derived geometry | Guard flips near large footprints; `placed>=3` cap (`:3509`) path |
| `grindSpots[i]`, `i` large | Shopfront rail/ledge gate flipped — `rnd()<0.16` at `:3676` now sees a different stream position, or street choice (:3619) changed | Upstream draw divergence (any earlier `rnd()` site); `rGrid` corruption (C3) |
| `seedState` only (spawn+grindSpots equal) | Tree-loop draw divergence with no grind impact: a post-guard draw skipped/added at `:3738-3739` / `:3792` (gridregress R2 cascade) — later trees are still wrong even though headline fields match | `clearOfBuildings` flips at `:3737` (r=11) / `:3791` (r=9); centre-cell false-pass becoming a rejection |
| `seedState` + counts equal but `grindSpots` equal too | Considered impossible-by-construction; treat any occurrence as harness error and escalate | Stash/diff-site tampering — check §4 static leg |

Tier-2 staged checkpoints (§2.2) refine the row to a loop segment when this
table is ambiguous.

## 4. Where the test lives: pytest tripwire + headless harness (both, different claims)

| Piece | Home | Runs | Proves | Cannot prove |
|---|---|---|---|---|
| **Static tripwire** `tests/test_placementsnap.py` | In-suite (`pyproject.toml` testpaths already `tests/`; `python -m pytest tests -q`, no Blender, no browser) | Every CI/local suite run | Stash exists **exactly once**, sits before `return {cx, cy}` in `buildWorld`, contains no `rnd(`/`forNear(`/`.push(`/assignment to placement locals; `__rsw.placementSnapshot` written nowhere else; `addBB` call sites = `collGrid` only and `new Grid` count = 3 (carried from collgrid §2.5, asserted here so it cannot rot silently) | Any runtime identity — a semantically wrong grid change can pass every regex |
| **Headless harness** | `tools/placementsnap_harness.py` (new at implementation slice; **not** in pytest testpaths, no new dependency in `pyproject.toml`) | Manually at slice gates (P0, S1, S2a, M) by the boss lane's existing browser driver | The actual byte-identity claim (§5), negative control (§5.5), rects-gate validity, per-field localization report (JSON to stdout/file) | Phone performance — desktop evidence proves *no-change*, never fps (standing rule; soak gates S2b→S2c separately) |

Why not pytest-only: `tests/` has zero JS-execution cover today (grep over
`tests/` for `__rsw|Grid|buildWorld`: 0 hits) and the repo carries no browser
dependency; pulling Playwright into the default suite for a gate-time proof
would tax every run. Why not harness-only: without the tripwire, the stash
itself can drift (someone "tidies" it into calling a helper that draws)
between gate runs and the harness compares two different instruments. The
split matches the repo's existing shape: Python tests guard invariants,
`__rsw` probes + external drivers produce runtime evidence (guardcensus /
rectsgate lanes already assume this driver model).

Harness contract (implementation slice, driver-agnostic): inputs = baseline
origin, candidate origin, served-data paths for expectation recomputation;
it owns no browser lifecycle beyond "open fresh context at origin, poll
snapshot, return string" so it wraps whatever driver the lane already uses
for `__rsw` probes. Output report: `{valid, rectsN, gridBBsN, sha256,
perFieldHashes, firstDivergence, dataHashes, engineVersion}` per capture.

## 5. Proof bar (binding for P0 and for the S2a gate)

1. **Baseline-baseline identity:** two fresh-context valid captures of the
   same tree byte-identical (hashes printed). Failure here invalidates the
   harness run, not any candidate.
2. **Candidate identity (the claim):** valid baseline capture vs valid
   candidate capture (S1, then S2a) whole-string byte-identical, SHA-256
   printed for both. Any diff = shared-instance (or stash) leak ⇒ block
   S2b. For S1 the expected result is identity (counter bumps draw nothing);
   for S2a identity is the collgrid Leg-2 requirement verbatim.
3. **Static leg:** `tests/test_placementsnap.py` green; collgrid §2.5 grep
   table (`add`/`forNear` `:2637-2653` and `bGrid`/`rGrid` construction
   `:3419-3445` byte-unchanged; `addBB` sites; `new Grid` count = 3).
4. **Invalid-run handling demonstrated:** one deliberately broken rects
   fetch (blocked route or >4 s delay) ⇒ harness labels the capture
   INVALID and retries — never FAILs a candidate, never compares branches.
5. **Negative control:** throwaway shared-`bGrid` `addBB` at `:3438`
   (gridregress slice-M shape, dedup absent) ⇒ harness FAILs with
   localization (§3.4: spawn `count` and/or `seedState` divergence).
   A harness that passes this control proves nothing; this leg is what
   distinguishes a test from a hash printer. Control tree is discarded,
   never committed.
6. **No phone claim:** legs 1–5 are desktop/headless no-change evidence.
   The S2b→S2c phone soak requirement (collgrid §5 Leg 3) is unchanged
   and independently binding.

## 6. Slice order vs epoch/index slices

| Slice | Content | Snapshot role |
|---|---|---|
| **P0** (new, this design) | §2.1 stash only, landed alone before S1. Permanent inert probe (one stringify per load), not throwaway-per-run: re-adding an identical stash by hand at each gate is drift bait, and the tripwire (§4) keeps the shipped copy honest | Baseline instrument exists at pre-S1 HEAD. Exit: §5 legs 1, 3 (+4 harness-side) |
| **S1** collepoch (alone) | `collVersion` + 3 bumps (A `:3411`, B `:2330`, C `:4571`) + `collState()` probe | Informational re-verification (§5 leg 2): bumps touch no placement state, identity expected. Cheap, run it |
| **S2a** collgrid index | `addBB` + separate `collGrid` + `pushOutGrid`, `?coll=` default `linear` | **Binding gate:** §5 legs 1–5 must pass before S2b. Snapshot at `:3803` structurally precedes any lazy `collGrid` build (first `pushOutGrid` call), so identity here + static leg = leak impossible via the sanctioned path |
| **S2b** default flip → `grid` | One-line mode default | Snapshot identity already proven at S2a; S2b changes no build-time code. Phone soak gates S2b→S2c (carried) |
| **S2c** cleanup | Delete linear path + dual dispatch | No snapshot requirement (no placement-adjacent change) |
| **M** deliberate `bGrid` fix (separate, later) | Multi-cell `bGrid` + deduped C1/C2 (gridregress slice M) | Harness switches to **diff-report mode**: divergence is expected; report (§3.4 + Tier-2 stages) becomes the town-regeneration review artefact, reviewed and re-baselined explicitly — never auto-passed |

Ordering rule: P0 before S1 because S1's bump site A (`:3411`) sits inside
`buildWorld` — capturing the pre-S1 baseline with the shipped instrument is
what makes S1's informational check and S2a's binding check the *same*
measurement. Landing the stash inside S2a instead would conflate
instrument-introduction with the change under test.

## 7. Top risks

1. **Rects race manufactures false FAILs.** The 4000 ms timeout (`:7016`)
   makes branch choice machine-load-dependent; an ungated comparison of an
   OSM-only candidate against a rects-loaded baseline FAILs spuriously (or
   worse, a same-branch fluke PASSes). Mitigation: §3.2 gate + bounded
   retries + INVALID labelling (§5 leg 4 demonstrates it).
2. **Cross-engine byte fragility.** `atan2`/`hypot` last-ulp variance and
   `JSON.stringify` number formatting are same-engine deterministic, not
   cross-engine contractual. Mitigation: pin browser+version across the
   pair (§3.1); baseline-baseline leg (§5.1) catches environment drift
   before it can be misread as candidate divergence.
3. **Stash becomes a placement participant.** A future tidy that routes the
   stash through a helper calling `rnd()`/`forNear`, or snapshots *after*
   `mergeBlenderCollision`, silently changes the instrument (draws shift
   or pre-merge fields read post-merge arrays). Mitigation: §4 tripwire
   (single site, banned tokens, anchor before `:3803` return) + §3.4's
   impossible-row escalation.
4. **Post-hoc reconstruction temptation.** Reading `__rsw.town.buildings`
   after load and calling it "pre-merge" (guardcensus R2) — counts will
   mismatch mysteriously at merge-touching slices and erode trust in the
   gate. Mitigation: snapshot string is the only sanctioned source (§2);
   harness forbids recomputing snapshot fields from live `town`.
5. **`seedState` equality is a fingerprint, not a proof of identical trees.**
   A compensating pair of guard flips (one extra rejection + one fewer,
   draws netting to the same LCG state) is arithmetically conceivable and
   measure-zero in practice (state space 2³¹−1); spawn + full `grindSpots`
   equality shrinks the gap further. Accepted for the gate claim ("no
   placement-relevant drift detected by any observable decision"); Tier-2
   counters (accepted-station counts per guard site) close it fully if a
   future slice needs certainty — noted, not built (`shortcut:`).
6. **Data regeneration invalidates expectations, not the method.** New
   `town.json`/`blender_buildings.json` changes every count; harnesses with
   baked `2439`/`3665` (rectsgate R1) would INVALID-loop forever.
   Mitigation: §3.2 offline recomputation from served bytes, every run.
7. **Cache/skew pairing.** Baseline origin serving stale rects against
   candidate fresh town (or reverse) produces a confident wrong verdict.
   Mitigation: fresh contexts + cache bypass + per-run data SHA-256 (§3.1).

---
Skipped: no code applied, no browser run (lane), no `buildWorld` execution;
harness implementation and the §4 tripwire are specified here, built at the
P0 slice. Risk the owner must know: until P0 lands, *any* placement-safety
claim for S1/S2a rests on static construction arguments alone (strong, but
unaudited by execution) — and the centre-cell false-pass (gridregress R1)
means the snapshot will faithfully prove S2a preserves a real placement
bug; slice M, not this test, is where that bug gets fixed.
