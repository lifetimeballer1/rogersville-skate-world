# SWARM3 2026-12-14 — `mergeBlenderCollision` idempotence + base-tail orphaning audit

Scope: junction `rogersville-world` only, game HEAD `52dbde2` (verified
`git rev-parse --short HEAD` = `52dbde2` this pass). Cloud/light: read/grep
only, no code/browser edits. Counts: offline Python replica of the fold
`:2260-2331` over shipped `town.json` (2557 OSM) + `web/blender_buildings.json`
(2439 rects), run this pass — not a runtime claim. Parents:
`SWARM3_20261214_ghostdrops.md` (G3), `…_rebuildtrig.md` (R2/R4),
`…_collepoch.md` (queued `collVersion` spec, still 0 hits in `web/`).
Prompt's `:2320/:3384` wholesale sites are `:2325/:3408` at this HEAD.

## Verdict: **NOT IDEMPOTENT — latent-safe today, unsafe the moment any retry/re-merge path exists**

`mergeBlenderCollision` (`web/game.js:2260-2331`) is a one-shot fold with no
once-guard, no identity tagging, no tail preservation, and no return value.
A second call with the same rects: (a) re-keeps every appended rect (each
overlaps itself), (b) appends all 2439 rects again **by reference**, so
`town.buildings` holds duplicate references (+2439 length per extra run,
verified §3), (c) silently drops terrain base-tail pieces that overlap no
rect while `__rsw.baseColliders` still counts them, and (d) overwrites
`__rsw.collisionDropped` with `[]`, destroying run-1 evidence. Today this is
unreachable: exactly one call site (`:7053`), merge is not probe-exposed, the
tail is empty at merge time (boot order), and there is no late-rects/retry
hook. It activates with the most natural phone fix — retrying the 4 s rects
timeout (`:7035-7037`) — or any buildWorld reset feature. **The idempotence
guard + tail-preserve must land before any retry path, not after.** Queued
`collVersion` (collepoch) does not fix this: it signals replacement, it does
not prevent duplication (§5).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Re-merge | Any second `mergeBlenderCollision(rects)` call in one page session, incl. a legitimate late-rects retry after the 4 s timeout (`:7037`) |
| Base tail | ≤64 fresh footprint pts arrays appended by `rebuildBaseColliders` (`:4580-4582`), identities held in `baseTailPolys` (`:4514`); walk-through/rubble/open-gate pieces excluded (`:4574-4576`) |
| Tail orphaning | Tail refs in `baseTailPolys` absent from `town.buildings` after a wholesale replace/fold-drop; colliders gone (walk-through walls) until next rebuild, probe count unchanged |
| Identity strip | `rebuildBaseColliders` removal by `Set(baseTailPolys)` reference equality (`:4559-4567`) — finds only refs actually present in the current arrays |
| Static set | Post-merge colliders before tail: 3659 at HEAD data (1220 kept OSM + 2439 rects) |
| Epoch (`collVersion`, queued) | Monotonic replacement counter spec'd in collepoch §2 (3 bump sites, 0 shipped); would bump once per merge run, dup or not |

## 1. Merge contract audit (`HEAD 52dbde2`)

| # | Contract element | Site | Finding |
|---|---|---|---|
| 1 | Call count | def `:2260`, sole call `:7053` (`if (rects) merge…`) preceded by `buildWorld :7041`, `initBase :7051` | **Exactly one call site in `web/`.** No retry, no `location.reload` path, no reset feature re-calls it (grep `buildWorld(\|mergeBlenderCollision(` = defs + `:7041/:7053` only) |
| 2 | Probe exposure | — | **Neither function is on `window.__rsw`** (grep: exposes are `basePlaceAt :5283`, `rebuildBaseColliders :5307`, raw `base :5280`, `collisionDropped :2324`). Module-scope functions are unreachable from console/probe today — collepoch fixture E2 ("probe re-run merge") is **not drivable** without a harness exposure |
| 3 | Input assumption | fold `:2291-2322` over `town.buildings[i]`/`town.buildingBB[i]` | Assumes pristine OSM set from `buildWorld :3408-3418` (2557, parallel BBs). No tag distinguishes OSM pts from previously appended rect pts — both are plain `[x,y][]` arrays |
| 4 | Rects argument | `bbs`/`rectArea` `:2271,2281`; append `:2327-2330` | Same array also passed to `buildWorld` (`:7041`) for the bGrid fold (`:3428-3443`, independent fold). Rect pts pushed **by reference** (`town.buildings.push(pts)` `:2328`) — array identity is shared with the caller's `rects` |
| 5 | Null guard | none in function; caller gates `if (rects)` `:7053` | `mergeBlenderCollision(null)` throws at `rects.map` `:2271`. Contract is caller-side only; timeout path (`:7037` → `rects=null`) correctly never calls |
| 6 | Parallel-array invariant | reads `town.buildingBB[i]` `:2292`; writes both `:2325-2326`, pushes both `:2328-2329` | Desync throws (`bb[0]` on undefined `:2293`). Tail appends preserve it (`:4580-4581` push both) — holds today |
| 7 | Atomicity | synchronous, no `await` in `:2260-2331` | No interleaving mid-fold; a throw mid-fold leaves `town.buildings` = partial `keptPts` without rects (no rollback) |
| 8 | Side effects besides arrays | `window.__rsw.collisionDropped = dropped` `:2324` (overwrite) | No return, no counter, no epoch bump (none exists), no `__rsw.baseColliders` refresh → probe surface stale after re-merge (§3) |
| 9 | Replacement sites (grep-exhaustive) | `town.buildings =` at `:2325` (merge), `:3408` (buildWorld), `:4565` (tail strip) | Only these three assign the pair; appends only at `:2328-2329`, `:4580-4581`. Any future site is outside every queued guard unless added to collepoch §1 |

## 2. Tail append/strip identity

- **Append:** `rebuildBaseColliders :4557-4593` — strip (below), reset
  `baseTailPolys=[]` (`:4568`), then per piece `pts = fp.corners.map(…)`
  (**fresh array per rebuild**, `:4579`) pushed to both arrays and recorded
  (`:4580-4582`). Identity is valid only until the next rebuild.
- **Strip:** conditional `if (baseTailPolys.length && town.buildings.length)`
  (`:4559`); `Set` of recorded refs scanned over current arrays (`:4560-4564`);
  survivors (non-tail) go to fresh `keptPts/keptBB`, assigned wholesale
  (`:4565-4566`). Refs already absent (orphaned) simply match nothing — strip
  is a no-op for them, then fresh tail re-appends. **Self-heal requires a
  rebuild trigger** (place/remove/gate/repair/raid/switch/exit/boot —
  rebuildtrig §1, call sites `:4440,4469,4657,4676,4710,4722,4826,4835,4842,
  4999,5018,5215,5330` at this HEAD); merge itself never triggers it.
- **Guard asymmetry:** early return `if (!base || !base.isLoaded()) return`
  (`:4558`) precedes the strip — while unloaded, `baseTailPolys` is neither
  stripped nor reset, so refs freeze across any merge in that window.
- **Probe lie:** `__rsw.baseColliders = baseTailPolys.length` (`:4591`) counts
  recorded refs, not refs present in `town.buildings`. After orphaning it
  reports colliders that are not there (replica §3, tail-A).
- **External ref holders:** `initSurvival` hands pre-merge `town.buildings`
  to `planRouteNodes` (`:6941-6947`); that consumer is synchronous
  (`scavenge.js:119-136`, no retained ref), so the `:2325` replacement is
  harmless there — but it proves array identity is not stable across boot.

## 3. Idempotence traces (replica, HEAD data; tail = 2 synthetic pieces)

Run 1 (boot-shaped): kept OSM 1220, dropped 7 records (5 frontage + 2 parcel),
total **3659**, unique refs 3659. Run 2 input = 3659 + tail-A (in-terrain,
no rect overlap) + tail-B (outside `TERRAIN_RECT :2272`):

| Run | Kept | `dropped` | Length | Unique refs | Dup refs | Tail-A | Tail-B |
|---|---|---|---|---|---|---|---|
| 1 | 1220 | 7 | 3659 | 3659 | 0 | — | — |
| 2 | 3660 | **[]** | **6099** | 3660 | **2439** | **dropped, unrecorded** | kept (`!terrain` `:2319`) |
| 3 | 6099 | [] | **8538** | 3660 | **4878** | absent | kept |

Mechanics, per element kind on re-run:

- **Appended rects (2439):** each rect's bbox overlaps itself (`:2300-2301`,
  +3 m) → `overlaps=true`; area ≪3000 and no sig match → kept (`:2319`).
  Same refs land in `keptPts` **and** are pushed again by `:2327-2330` —
  growth is **linear +2439/run**, duplicates are same-object (detectable:
  `new Set(town.buildings).size !== town.buildings.length`).
- **Kept OSM (1220):** predicate inputs unchanged → re-kept identically.
  Ghosts already gone stay gone; frontage/parcel rules find nothing
  (rects don't match sigs `:2308-2311`, areas too small `:2312`) →
  `collisionDropped` overwritten to `[]` (`:2324`), erasing run-1 evidence.
- **Tail-A type (in-terrain ∧ no rect overlap):** fails `overlaps || !terrain`
  (`:2319`) → silently dropped (no record; only rule-5/6 hits record, `:2316`).
  Orphaned in `baseTailPolys`; walk-through until next rebuild.
- **Tail-B type (outside terrain, or overlapping any rect):** kept by the
  fold, reference intact → next identity-strip finds and removes it,
  re-appends fresh geometry. Survival is accidental (placement geography),
  not a merge feature — most in-terrain player walls are tail-A type.

Practical effect of duplicates (when S2 index lands or not): `pushOut`
(`:3839-3845`) iterates dup refs (double push-out resolution where inside,
2× scan cost per run), camera clamp iterates `buildingBB` dups likewise.
No crash; wrong-but-stable physics plus linear bloat per re-run.

## 4. Repeated-load / re-entry paths

| Path | Site | Re-merge risk |
|---|---|---|
| Page reload | fresh module: `town` empty `:2420`, `baseTailPolys=[]` `:4514`, rects refetched | None — idempotent by restart; all state (incl. any future epoch) resets |
| Run restart (`startRun :5847`, btn `:4106`) | resets run state, `placePlayer()` only | None — never touches `town.buildings`/base |
| Late rects after 4 s timeout | race `:7035-7037`; `blenderRectsP.then` (`:7036`) only tags `__rswRectsSource` | **No late-merge hook exists** — rects lost for the session. Adding one ("retry on arrival") creates the first legitimate re-merge-shaped call; if the player placed base pieces meanwhile, that call is a run-2 trace with a live tail |
| `buildWorld` re-entry (hypothetical; sole caller boot `:7041`) | wholesale OSM install `:3408-3409` from (same) parsed `data` | Resets static set to 2557 OSM, orphans tail **and** rects; self-heals only if caller re-runs merge (→ tail-A loss window) — and merge becomes run-2-shaped only if re-entry reuses post-merge arrays instead. No reset feature exists today |
| `initBase` re-entry (sole caller `:7051`) | recreates `base`, reassigns `__rsw.base*` (`:5280-5314`); `baseTailPolys` module-level, **not reset** | Stale refs strip no-op against new arrays; fresh `ready.then` rebuild (`:5330`) re-appends. Hypothetical only |
| Boot ordering | `buildWorld :7041` → `initBase :7051` → `merge :7053` (sync) → `ready.then` load+rebuild `:5315-5330` (async) | Tail empty at merge (load hasn't run) → orphaning impossible at title today. The window is protected by microtask ordering, not by any guard |

## 5. `__rsw.basePlaceAt` probe interactions

- `basePlaceAt` (`:4433-4455`, exposed `:5283`) is the probe's place path:
  success → `rebuildBaseColliders()` (`:4440`) → tail appended by identity.
  Pre-ready calls fail cleanly (`tryPlaceAt` ghost/cell checks,
  `base.js:501-505`) — practical probe placement is post-boot, post-merge.
- **Place → re-merge (future/harness):** tail-A walls vanish (walk-through),
  tail-B walls survive by geography; `baseColliders` probe still counts both
  types. Recovery is next rebuild trigger, not automatic.
- **Place → double-merge → place:** rebuild scans the duplicated 6098-array,
  strips tail refs (rect dups untouched — not in `baseTailPolys`), appends
  tail correctly. Placement works; duplication is permanent for the session.
- **Raw bypass:** `__rsw.base` (`:5280`) `tryPlaceAt/removeAt/load` mutate
  pieces with no rebuild (rebuildtrig R1) — a subsequent merge folds arrays
  that never contained those pieces; next wrapper rebuild still self-heals.
  Distinct window from orphaning; same detector needed (§7).
- **`__rsw.rebuildBaseColliders` (`:5307`) / `baseReset` (`:5314`):** direct
  heal for tail only. Neither merges, neither dedups rects.

## 6. `collVersion` epoch interaction (queued collepoch spec, 0 shipped)

- **Epoch ≠ idempotence.** S1 bumps (collepoch §2.2; at this HEAD: A after
  `:3418`, B after `:2330`, C at `:4591`) make replacement *observable* to a
  lazy index/guard. A double-merge bumps twice and the S2 index faithfully
  indexes the duplicated 6098 set. Content duplication is untouched.
- **What epoch does heal:** S3's guard key `epoch|site|serialize|gates`
  (collepoch §3.2) misses after any merge (epoch changed) → strip+rescan
  re-appends the tail. Tail-A orphaning becomes transient-by-construction
  *once S3 ships and only on the next rebuild call* — the walk-through
  window between re-merge and that call remains.
- **Bump placement pin for B:** at function end after `:2330`, not at the
  `:2325` assignment — an epoch published mid-install lets a lazy index
  cache the rect-less partial set as valid (collepoch §1). A future
  once-guard early-return must **not** bump (no replacement occurred;
  a bump there is safe-but-wasteful dirtying, and breaks DM8 accounting).
- **Fixture gap:** collepoch E2 assumes probe re-running merge; §1 row 2
  shows merge is not exposed. E2 needs a test-only exposure or the §7
  retry path to drive — spec must say which before S1 proof is claimed.
- **Reset semantics:** epoch is a module `let` (collepoch §2.1) — reload
  restarts at 0. Cross-session comparisons need a boot nonce; fixtures
  compare deltas within a session only.

## 7. Top 5 risks

| # | Risk | Trigger / evidence |
|---|---|---|
| R1 | **Late-rects retry activates everything at once.** The 4 s timeout (`:7037`) will tempt a retry/resume feature; naive implementation = run-2 trace with a live player tail (dup rects + tail-A walk-through + evidence wipe) in a single "fix" | `:7035-7037`, §3 |
| R2 | **Tail orphan window is silent and probe-blind.** `baseColliders` counts recorded refs (`:4591`), merge drops tail-A unrecorded (`:2319` else-branch), `collisionDropped` resets to `[]` (`:2324`) — all three surfaces look healthy while walls are walk-through | §2, §3 |
| R3 | **Unbounded linear duplication.** +2439 refs/run (8538 by run 3, replica); `pushOut`/camera iterate dups, future S2 index indexes them faithfully. No cap, no detector (`Set` size vs length) shipped | `:2327-2330`, §3 |
| R4 | **Epoch misconception.** Landing collepoch S1/S2 and declaring re-merge "handled": epoch bumps per dup run, guard heals tail on next rebuild, static duplication persists for the session and bakes into any index/count probe | §6 |
| R5 | **`buildWorld` re-entry semantics undefined.** A future reset/retry that re-calls `buildWorld` resets static to OSM-only and orphans tail+rects at `:3408`; with or without re-merge both shapes are wrong (missing rects vs tail-A loss) and neither is guarded or logged | `:3408-3409`, §4 |

## 8. Slices (design only, nothing applied)

### S — once-guard + counters (½ day, must precede any retry path)
Module `mergeDoneGen` set at end of merge (`:2331`-equivalent), cleared only
at the `buildWorld` install (`:3418` — generation semantics, DM5). Second
call in same generation: return early, no bump (when epoch lands), publish
`__rsw.mergeState = {calls, refused, rectsN, gen}`. Cheap invariant probe:
`new Set(town.buildings).size === town.buildings.length`. Blocks R3/R4
miscounts; does **not** by itself preserve a live tail on a first late merge
(DM6) — that's M.

### M — tail-preserving merge (1 day, with S)
Before the fold, identity-strip `baseTailPolys` from the working arrays
(extract the `:4559-4567` block into a helper shared with
`rebuildBaseColliders`); after rect append (`:2330`), if `base &&
base.isLoaded()`, call `rebuildBaseColliders()` to re-append fresh tail.
Merge then never folds tail geometry at all. Also: only overwrite
`collisionDropped` on a completed first merge of a generation; publish
`droppedBaseN` count for the unrecorded else-branch. Kills R1/R2.

### L — construction-level idempotence (separate lane)
Pure fold extraction shared by bGrid/merge (ghostdrops M) + rect-identity
tagging: a module `Set` of appended rect refs, cleared at buildWorld
install; fold skips refs already tagged and appends only untagged rects.
Removes reliance on call discipline entirely. Epoch (collepoch S1) lands
independently before S2/S3 as queued; bump only on completed replacement.

## 9. Proof bar (double-merge scenarios — all binding)

Harness note: DM2–DM4/DM7 need a test-only merge exposure (or the M retry
path); at HEAD they are documented known-fails (§3 replica), not passable
fixtures. After each: `town.buildings.length`, `Set` unique-ref count,
`collisionDropped.length`, expected-tail recomputed from `listPieces()`
filters (`:4574-4576`), `__rsw.baseColliders` == tail actually present.

| # | Scenario | Pass |
|---|---|---|
| DM1 | Boot single merge | 3659 static, 7 dropped records, uniq == length |
| DM2 | Immediate second merge, same rects | Length/uniq unchanged (3659), dropped still 7, zero epoch delta (post-S1) |
| DM3 | Place tail-A + tail-B walls → merge | Both tail refs present exactly once; `pushOut` hits both centres; length 3659+T |
| DM4 | Place → merge → merge again | As DM3; no dup rect refs; `baseColliders` == present tail |
| DM5 | `buildWorld` re-entry (same data) → merge | 3659+T after rebuild, 7 fresh records, uniq == length (generation reset works) |
| DM6 | Boot `rects=null` (timeout shape) → place base → first merge (late retry) | **Allowed and correct:** 3659+T, tail intact — distinguishes once-per-generation (S) from never-again |
| DM7 | `merge(null)` | No-op per pinned contract (or throws pre-S by design, pinned); arrays byte-identical refs after |
| DM8 | Epoch accounting (post-collepoch S1) | DM2/DM4 refusals: 0 bumps; DM3/DM6 completed merges: +1 each; S2 index rebuilds exactly once per bump |

Plus carried gates: runtime counts printed by probe (replica ≠ runtime
claim), phone Safari is acceptance; desktop/headless is supporting only.

---
Skipped: browser/device run and any code change (cloud/light lane). Replica
script was throwaway scratch in temp, not committed. Risk the owner must
know: **the safe-today story rests entirely on "merge runs once, early,
with an empty tail" — the first retry/reset feature breaks all three
invariants at once, and the queued epoch spec neither prevents it nor
(see DM2 exposure gap) can currently even be fixture-tested against it.**
