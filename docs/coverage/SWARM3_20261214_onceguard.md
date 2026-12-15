# SWARM3 2026-12-14 — `mergeBlenderCollision` once-guard + tail-preserving merge spec

Scope: junction `rogersville-world` only, game HEAD `33ca7a0` (verified
`git rev-parse --short HEAD` = `33ca7a0` this pass). Cloud/light: read/grep
only, **no code/browser edits — diff snippets NOT applied**. Parents:
`SWARM3_20261214_remerge.md` (audit + replica run1 3659 / run2 6099, §3/§8-S/M,
written at `52dbde2`), `…_collepoch.md` (queued `collVersion` E2 spec, 0 hits in
`web/`), `…_spatialconsumer.md` §1 (S1 bump-site table). This doc is the
diff-ready slice spec remerge §8-S/M deferred; DM1–DM8 adapted to HEAD.

Line-shift note: between `52dbde2` and `33ca7a0` only commit `33ca7a0` touched
`web/game.js` (+86/−42) and its hunks avoid the merge/tail/install regions
(verified by diff hunk headers) — semantics identical to the remerge replica,
lines moved (def `:2260→2275`, replace `:2325→2340`, install `:3408→3427`,
strip `:4559→4578`). Data re-counted this pass: `town.json` 2557 buildings,
`web/blender_buildings.json` 2439 rects — replica arithmetic still applies.

## Verdict: **SPEC READY — land OG-1 (guard+tail+counters) before ANY retry/late-rects path; epoch bump is one conditional line inside it**

Design in one paragraph: a module `mergeDone` flag, set **only at the end of a
completed merge** and cleared **only at the `buildWorld` pristine install**
(after `:3437`), makes merge once-per-generation: a second call in the same
generation refuses (no fold, no bump, counters only), while a legitimate
**late first merge after the 4 s timeout is allowed** (`mergeDone` still false —
the boot caller simply never called it). Around the fold, the base tail is
identity-stripped by reference before the fold and the **same refs re-pushed**
after the rect append — merge never folds tail geometry, never orphans
`baseTailPolys`, and needs no `rebuildBaseColliders()` call (which also avoids
the double epoch bump a rebuild-inside-merge would cause). `collVersion`
(collepoch E2) bumps **once, at merge end only**, after tail restore; refusals
never bump. Everything below is `web/game.js` at `33ca7a0`; snippets are spec
text, not applied.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Generation | One pristine-input lifetime: from a `buildWorld` install (`:3427-3437`) until the next one. Reload starts gen 0 |
| Once-guard (`mergeDone`) | Boolean, false at load/install, true only after a completed merge; refuses further merges this generation |
| Pristine input | `town.buildings/buildingBB` as installed by `buildWorld` (OSM-only, 2557, tail-free, rect-free) — the only input the fold is proven on |
| Tail strip/restore | Same-reference removal of `baseTailPolys` entries before the fold and re-push after rect append (§3.2); refs stay valid throughout |
| Refusal | Early return (already-done / null / empty rects): zero array writes, zero epoch bump, counters +1 |
| Epoch bump site B | Collepoch E2: the single `collVersion++` at merge end (after restore), conditional on S1 having landed |

## 1. Merge audit at `33ca7a0` (file:line)

| # | Element | Site | Finding |
|---|---|---|---|
| 1 | Def + fold | def `:2275`; `bbs`/`rectArea` `:2286,2296`; fold `:2306-2338`; keep rule `:2334` (`overlaps \|\| !terrain`) | One-shot fold, no guard, no return, no counters. Assumes pristine input; rects self-overlap on re-run → kept + re-appended by reference (`:2334-2336`, `:2342-2344`) |
| 2 | Publish | `__rsw.collisionDropped = dropped` `:2339`; replace pair `:2340-2341`; rect append `:2342-2345` | Run-2 overwrites run-1 drops with `[]` (remerge §3). Rect pts pushed **by reference** from caller's array (`:2343`) |
| 3 | Call sites | def `:2275`; sole call `:7097` `if (rects) mergeBlenderCollision(rects)`, after `buildWorld :7085`, `initBase :7095`; race `:7079-7081` (4 s → `null`) | Exactly one call site in `web/`; no late-rects hook exists (`blenderRectsP.then` only tags source). DM6's “late first merge” needs a future caller — enabled safely by §3, not built here |
| 4 | Pristine install | `town.buildings = buildings.map(...)` `:3427`; `town.buildingBB = …` `:3428-3437` | Site A (collepoch). The **only** correct place to reset the guard: end of install, not `buildWorld` entry (a throw before `:3427` leaves the old merged arrays live, so `mergeDone` must survive) |
| 5 | bGrid sibling fold | `:3445-3464` (OSM-only when `rects=null` at `:3447`) | Independent fold for downtown anchor/census. A late merge does **not** re-seed it — DM6 limit, §4-R4 |
| 6 | Tail append/strip | `baseTailPolys` decl `:4533`; `rebuildBaseColliders` def `:4576`; early-return `:4577` (`!base \|\| !base.isLoaded()`); identity strip `:4578-4586`; reset `:4587`; filters `:4593-4595` (walk-through/rubble/open-gate); fresh push `:4598-4601`; probe `:4610` | Strip is identity-`Set`, self-heals absent refs only *via a rebuild*. Merge currently folds tail refs as ordinary footprints: in-terrain tail-A silently dropped (unrecorded else-branch `:2334`), tail-B kept by geography (remerge §3) |
| 7 | State placement | `town` literal `:2435`; `__rsw` assign `:2451-2454`; `base` `:4280`; exposures `__rsw.base :5302`, `__rsw.rebuildBaseColliders :5329` | Merge def (`:2275`) precedes all of these *textually*, but is only **called** at `:7097` — after full module evaluation. New state after `:2435` is therefore safe (no TDZ at call time); same argument collepoch §2.1 uses for `collVersion` |
| 8 | Probe exposure | Neither merge nor counters on `__rsw` (grep: only `collisionDropped :2339`, `baseColliders :4610`) | DM2–DM4 not drivable today (remerge §1 row 2). OG-1 adds `mergeState()` + a merge exposure (§3.4) — safe to expose precisely because the guard lands in the same slice |
| 9 | Epoch | `collVersion` grep in `web/`: 0 hits | Collepoch S1 unlanded. OG-1 must not depend on it; the one bump line is conditional (§3.3) |

## 2. Why same-ref restore, not strip+`rebuildBaseColliders()`

Remerge §8-M prescribed strip → fold → `rebuildBaseColliders()`. Diff-ready
review rejects that variant for this slice, three reasons:

1. **Epoch double-bump.** A rebuild inside merge ends at site C and would bump
   (collepoch §2.2-C) *in addition to* site B — one logical replacement, +2,
   breaking DM8 accounting and forcing S2 to rebuild twice per merge.
2. **Loader dependence.** Rebuild early-returns at `:4577` when `!base.isLoaded()`
   — after the strip already removed the tail from the arrays, leaving
   `baseTailPolys` frozen/stale (the guard asymmetry, remerge §2). Same-ref
   restore works in every loader state because the geometry refs themselves
   are what is preserved.
3. **Scope honesty.** Merge is synchronous; pieces cannot change mid-merge, so
   re-deriving tail geometry from `listPieces()` recomputes identical corners
   — pure churn plus gate-visual rebuild (`:4611`). Healing raw-bypass drift
   is the rebuild's job (collepoch risk 5), not a side effect merge should
   silently acquire. Semantic pinned: **merge preserves colliders as they
   were**; `baseTailPolys` identity/length unchanged across a completed merge.

## 3. Guard spec (OG-1 — all snippets NOT applied)

### 3.1 State — after `town` literal `:2435`, beside where collepoch puts `collVersion`

```js
// --- spec only: web/game.js after :2435 ---
let mergeDone = false, mergeGen = 0;            // generation = pristine-install lifetime
let mergeCalls = 0, mergeRefused = 0;           // session-cumulative; gen distinguishes epochs
let mergeRectsN = 0, mergeTailKept = 0, mergeTailStaleN = 0;  // last completed merge
```

Not on `town` (data object handed to probes whole at `:2452`); not reset by
reload-only paths because reload re-evaluates the module. Counters are never
reset by `buildWorld` — only `mergeDone`/`mergeGen` move there (§3.5).

### 3.2 Merge head + tail strip — replace def line `:2275` opening

Order is load-bearing: guard → null/empty refusal → rect-derived computes
(throw here = malformed input, **zero mutations yet**) → tail strip → existing
fold unchanged (`:2305-2338` body reused verbatim on static-only arrays).

```js
function mergeBlenderCollision(rects) {
  mergeCalls++;
  if (mergeDone || !rects || !rects.length) { mergeRefused++; return; }  // refusal: no writes, no bump
  const bbOf = pts => { /* …unchanged :2276-2285… */ };
  const bbs = rects.map(bbOf);
  // … inTerrain/polyArea/rectArea/rectCen/FRONTAGE_SIGS unchanged :2287-2304 …
  // Identity-strip base tail: fold must never see tail refs (remerge §3 tail-A)
  const tailSet = baseTailPolys.length ? new Set(baseTailPolys) : null;
  const tailPairs = [];
  if (tailSet) {
    const keepPts = [], keepBB = [];
    town.buildings.forEach((pts, i) => {
      if (tailSet.has(pts)) tailPairs.push([pts, town.buildingBB[i]]);
      else { keepPts.push(pts); keepBB.push(town.buildingBB[i]); }
    });
    town.buildings = keepPts; town.buildingBB = keepBB;   // mid-merge replace: NO bump here (§3.3)
  }
  const keptPts = [], keptBB = [], dropped = [];
  town.buildings.forEach((pts, i) => { /* …unchanged fold :2306-2338… */ });
```

Notes: `merge([])` refuses — an empty rect set would otherwise fold to
“in-terrain OSM all dropped” (`overlaps` never true). Strip is unconditional
on loader state (§2 row 2) and duplicate-safe by the rebuild invariant (each
tail ref pushed once, `:4601`). If `baseTailPolys` holds refs already absent
(pre-orphaned by a `buildWorld` re-entry), strip finds fewer pairs —
surfaced as `mergeTailStaleN` (§3.3), healed only by a rebuild, pinned DM5.

### 3.3 Merge end — after rect append `:2345`, before function close `:2346`

```js
  rects.forEach((pts, i) => { town.buildings.push(pts); town.buildingBB.push(bbs[i]); }); // unchanged
  for (const [pts, bb] of tailPairs) { town.buildings.push(pts); town.buildingBB.push(bb); } // same refs back
  collVersion++;   // ONLY IF collepoch S1 has landed (E2 site B). Absent pre-S1 is correct, not a bug.
  mergeDone = true; mergeRectsN = rects.length;
  mergeTailKept = tailPairs.length;
  mergeTailStaleN = baseTailPolys.length - tailPairs.length;
}
```

End-sequence invariants: (a) exactly one bump per completed merge, after the
pair is fully installed — a bump at `:2340` would let a lazy index cache the
rect-less partial set (collepoch §1); (b) `mergeDone` last-ish, so any throw
above leaves it false and a retry is allowed; (c) `:2339` `collisionDropped`
overwrite now happens only on a completed first merge of the generation —
run-1 evidence survives refusals (DM2). Throw-residual (pinned, pre-existing
shape): a throw inside the fold after the strip leaves static-only arrays and
a missing tail until the next `rebuildBaseColliders()`; `mergeState()` exposes
it (`buildings` vs `tail` mismatch) — no rollback added in OG-1.

### 3.4 Counters probe + exposure — in the `__rsw` assign `:2451-2454`

```js
Object.assign(window.__rsw, {
  player, town, pushOut, pushOutExtra, rigs, state, input,
  ground: (x, y) => groundHeight(x, y),
  mergeBlenderCollision,   // NEW: DM fixtures + future late-retry caller; guard makes it safe
  mergeState: () => ({ done: mergeDone, gen: mergeGen, calls: mergeCalls,
    refused: mergeRefused, rectsN: mergeRectsN, tailKept: mergeTailKept,
    tailStaleN: mergeTailStaleN, droppedN: (window.__rsw.collisionDropped || []).length,
    buildings: town.buildings.length, buildingBB: town.buildingBB.length,
    tailRecorded: baseTailPolys.length,
    uniqueRefs: new Set(town.buildings).size }),   // probe-time only, never per-frame
});
```

Function not snapshot (collepoch §3.3 pattern — a copied number freezes).
`uniqueRefs === buildings` is the cheap dup detector (remerge §3); computing
it per probe call over ≤~3.7k refs is fine, per frame would not be.

### 3.5 Generation reset — in `buildWorld`, after install `:3437`

```js
  town.buildingBB = town.buildings.map(pts => { /* …unchanged :3428-3437… */ });
  mergeDone = false; mergeGen++;   // NEW (OG-1). Sibling line when S1 lands: collVersion++ (site A)
```

Cleared at install-complete, **not** at `buildWorld` entry (§1 row 4) and
**not** by `initBase`/`initSurvival`/run restart (`startRun` never touches the
pair — remerge §4). A different rects array mid-generation is refused
regardless of identity: once-per-generation, not per-rects-set (§4-R3).

## 4. Top risks

| # | Risk | Evidence / mitigation |
|---|---|---|
| R1 | **Retry feature lands before OG-1.** The 4 s timeout (`:7079-7081`) invites a late-rects hook; naive hook = remerge run-2 (6099 dup refs, tail-A walk-through, evidence wipe) in one “fix” | §1 rows 1–3. OG-1 is a landing precondition for any such hook (slice order §5); DM6 is the hook's proof bar |
| R2 | **Throw-after-strip tail window.** Fold throws post-strip (desync/malformed) → static-only arrays, tail absent until next rebuild; `baseColliders` probe still counts recorded refs (`:4610`) | §3.3 pinned residual; `mergeState()` length/tail divergence is the detector. Pre-existing shape, not introduced by OG-1 |
| R3 | **Refusal surprise:** caller passes a *different* rects set after a completed merge and is silently refused (only counter moves) | §3.5 semantics. Acceptable: no second rects source exists; construction-level fix is remerge-L tagging, separate lane |
| R4 | **DM6 partiality:** late merge restores colliders but not the `bGrid` downtown anchor / guard census seeded OSM-only at `:3445-3465` when boot timed out | §1 row 5. Named limit: late-retry slice must not claim spawn-anchor equivalence; re-seeding is its own problem |
| R5 | **Epoch mis-implementation:** bump on refusal, bump at `:2340`, or bump twice via rebuild-restore — each breaks DM8 / lets S2 cache a partial set | §2, §3.3 pin single end-bump; DM8 asserts delta ∈ {0,1} per call class |

## 5. Slice order

| Slice | Content | Depends on |
|---|---|---|
| **OG-1** | §3.1 state + §3.2 guard/strip + §3.3 end (+ conditional E2 line) + §3.4 probe/exposure + §3.5 reset. ~45 lines, `web/game.js` only, no behaviour change on the boot path (tail empty at `:7097` today) | Nothing. Land **before** any retry/reset feature |
| OG-2 | Collepoch S1 if not already landed: `collVersion` state + bumps at A (`:3437`-adjacent), B (§3.3 line), C (`:4610`-adjacent) + `collState()`. If S1 lands first, OG-1 simply includes the §3.3 line uncommented | Independent of OG-1; order between OG-1/OG-2 free, combined landing preferred |
| OG-3 | Late-rects retry hook (future caller of the exposed merge): re-drive `if (rects) merge…` on late `blenderRectsP` resolution. Separate lane, gated on DM6 | OG-1 proven (DM1–DM5, DM7) |
| OG-L | Construction-level idempotence (remerge §8-L): rect-ref `Set` tagging shared by bGrid/merge folds. Removes reliance on call discipline entirely | OG-1; optional hardening |

Out of scope (named): bGrid re-seed on late merge (R4), fold rollback on throw
(R2), `buildWorld` re-entry tail healing beyond probe visibility (DM5).

## 6. Proof bar (DM1–DM8 adapted to `33ca7a0` — all binding)

Harness: drive via `__rsw.mergeBlenderCollision` / `__rsw.mergeState()`
(OG-1 §3.4) + `__rsw.basePlaceAt` / `__rsw.rebuildBaseColliders`. After each:
`mergeState()` fully printed (replica ≠ runtime claim; expected 3659/1220/2439/7
from remerge §3 at identical data counts — recompute if runtime differs >10%),
`uniqueRefs === buildings`, `collisionDropped.length`, tail-present count
(`baseTailPolys` refs ∩ `town.buildings`).

| # | Scenario | Pass |
|---|---|---|
| DM1 | Boot single merge (rects within 4 s) | `done=true, gen=0, calls=1, refused=0`; 3659 static, 7 dropped records, uniq == length |
| DM2 | Immediate second merge, same rects | Refused: length/uniq/dropped **unchanged** (3659/7), `refused=1`, epoch delta 0 (post-S1) |
| DM3 | Place in-terrain wall (tail-A shape) + outside-terrain wall (tail-B) → **first** merge (post-timeout boot shape: `rects=null` boot, pieces placed) | Both tail refs present **exactly once, same objects**; `tailKept=2, tailStaleN=0`; `pushOut` hits both centres; length 3659+2 |
| DM4 | Place → merge → merge again | As DM3 + refusal accounting as DM2; no dup rect refs; `baseColliders` == tail actually present |
| DM5 | `buildWorld` re-entry (same data) → merge → `rebuildBaseColliders()` | `gen` incremented, merge allowed again: 3659 from merge alone with `tailStaleN=T` probe-visible, then 3659+T after rebuild; 7 fresh dropped records; uniq == length. (Merge alone does **not** heal the install-orphaned tail — pinned, §3.2) |
| DM6 | Boot `rects=null` (timeout shape) → place base → late first merge via OG-3 hook | **Allowed and correct:** `done=false` pre-call; 3659+T, tail intact same-ref; distinguishes once-per-generation from never-again. Anchor/bGrid equivalence **not** claimed (R4) |
| DM7 | `merge(null)` and `merge([])`, before and after a completed merge | Refused no-ops both times: array **references** identical before/after, `refused` +1 each, `collisionDropped` untouched. (Pre-OG-1 `merge(null)` throws at `:2286` — pin changes deliberately, §3.2) |
| DM8 | Epoch accounting (post-S1; pre-S1 substitute `mergeState` counters) | DM2/DM4-second/DM7 refusals: delta 0. DM1/DM3/DM6 completed merges: delta exactly +1 each, `collBuiltVersion` converges on next `pushOut`, exactly one S2 rebuild per bump |

Plus carried gates (not re-litigated): runtime counts printed by probe at
boot; phone Safari is acceptance for any OG-3 retry UX, desktop/headless is
supporting evidence only; OG-1 itself is phone-invisible (boot path unchanged)
but must be re-verified on device when OG-3 ships against it.

---
Skipped: browser/device run and any code change (cloud/light lane, per brief);
replica not re-run (data counts + touched-region diff verified identical to
remerge §3 inputs). Risk the owner must know: **OG-1's safety story is
“refuse everything after the first completed merge” — correct for exactly one
rects source per generation; the day a second rects source exists, refusal
becomes silent data loss (R3) and OG-L tagging stops being optional.**
