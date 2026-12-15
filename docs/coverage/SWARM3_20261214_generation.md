# SWARM3 2026-12-14 — `buildWorld` generation counter design

Scope: junction `rogersville-world` only, game HEAD `33ca7a0` (verified
`git log -1` = `33ca7a0` this pass). Cloud/light: read/grep only, **no code/browser
edits — diff snippets NOT applied**. Parents: `…_onceguard.md` (OG-1: `mergeDone`
cleared only at pristine install after old `:3437`), `…_collepoch.md` (S1 epoch
bumps at A/B/C), `…_collgrid.md` (S2 built stamp), `…_enclshadow.md` (§2.5 sig),
`…_placementsnap.md` (P0 snapshot), `…_rectsgate.md` (G1/G2 reload-once). At HEAD
none of `worldGen|mergeDone|collVersion|collGrid|placementSnapshot|rectsGate`
exists in `web/` (grep: 0 hits) — this is design over queued specs, not shipped code.
Prompt anchors `A:3394/B:2325/C:4554` are `93fc92e`-era lines; §1 maps them to HEAD.

## Verdict: **ADOPT one `worldGen`, bumped ONLY at site A after `:3437`; epoch stays the cache key, generation is provenance**

In one paragraph: `worldGen` counts completed pristine installs in this page load
(`0`=pre-install, `1`=first `buildWorld` install, `2`=first in-page re-entry, …).
It increments exactly once, synchronously with OG-1's `mergeDone` reset and S1's
site-A epoch bump — after the `town.buildings/buildingBB` pair install completes
(`:3437`), never at `buildWorld` entry or return. Sites B (merge) and C (tail
rebuild) never bump it: they are intra-generation mutations keyed by `collVersion`.
Consumers split cleanly — merge-once keys on generation, `collGrid`/enclosure/
rebuild-guard validity key on epoch, placement snapshot carries generation as a
field. Reload resets all module counters (gen `1` in every load), which is safe
in-page because every stamped cache dies with the realm; it only bites probe/
harness comparisons across loads, so probe exposes a per-load `loadId` beside
`gen` and generation is never persisted to storage.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Generation (`worldGen`) | Count of completed pristine installs (site A) in this load; `0` pre-install. Per-`buildWorld`-install, not per-replacement |
| Epoch (`collVersion`, S1) | Count of logical `town.buildings/buildingBB` replacements (A+B+C) in this load; bump ⟺ pair content may have changed |
| Load identity (`worldLoadId`) | Random/timeOrigin stamp minted once per module eval; distinguishes `gen=1` stamps across reloads/tabs. Probe/harness only |
| Pristine install (site A) | `buildWorld` wholesale fill `:3427-3437` (OSM-only, tail-free, rect-free) — the only gen/merge-reset point |
| Merged-gen stamp (`mergedGen`) | Generation in which the last completed merge ran (`0`=none); `done ⟺ mergedGen===worldGen>0` |
| Built stamp | `collBuiltVersion` (+ audit-only `collBuiltGen`): epoch/gen the live `collGrid` was built from; `built!==epoch` ⇒ dirty |

## 1. Install-site audit at `33ca7a0` (`web/game.js`, grep-exhaustive)

Grep `town.buildings\s*=|town.buildingBB\s*=|town.buildings.push|buildingBB.push`
returns only A/B/C below (reads elsewhere; `extraColliders.push :7023` is the
separate `pushOutExtra` list, not the pair — no bump, no gen).

| Site | HEAD lines (prompt-era anchor) | Mutation | Gen / epoch rule |
|---|---|---|---|
| **A** `buildWorld` (def `:3382`, sole call `:7085`) | `buildings` map `:3394-3396` (prompt `A:3394`); `town.buildings=` `:3427`; `town.buildingBB=` map `:3428-3437` | Wholesale pristine install; also ground/DEM setup before it (`:3400-3422`) does **not** touch the pair | **`worldGen++` + `mergeDone=false/mergedGen=0` + `collVersion++`, once, after `:3437`**, before `bGrid` comment `:3439` |
| **B** `mergeBlenderCollision` (def `:2275`, sole call `:7097`) | `collisionDropped=` `:2339`; replace `:2340-2341`; rect append `:2342-2345`; end `:2346` (prompt `B:2325`) | Ghost-drop fold + appends rects **by reference**; single boot caller after `initBase :7095`; rects raced ≤4 s `:7079-7081` | Gen: **no bump**; set `mergedGen=worldGen` at end. Epoch (S1): `collVersion++` once after `:2345` (OG-1 §3.3 end-bump; refusal never bumps) |
| **C** `rebuildBaseColliders` (def `:4576`) | Early return `:4577`; conditional strip assign `:4584-4585`; `baseTailPolys=[]` `:4587`; tail pushes `:4599-4601`; prune `:4603-4609`; publish `__rsw.baseColliders` `:4610`; visuals `:4611` (prompt `C:4554` = old publish line) | Identity-strip + re-derive tail (walk-through/rubble/open-gate filtered `:4593-4595`); ~16 callers (`:4459…:5352`) | Gen: **no bump**. Epoch: `collVersion++` once at `:4610`-adjacent (after prune, `collState` store uses post-bump value); early return never bumps |

Ancillary anchors: `town` literal `:2435`; `extraColliders` `:2441`; `__rsw` assign
`:2451-2454`; `__rsw` created `:286` (per load); `seedState` `:2642`; `buildWorld`
return `:3842` (placementsnap stash point); boot race `:7079-7081`, handoff
`:7082-7085`, merge `:7097`. Lines shifted +~39 since `726782d` (stash `:3803→3842`,
fill `:3438→3464`) — grep anchors govern, quoted lines are HEAD.

## 2. Counter spec (snippets NOT applied)

### 2.1 State — after `town` literal `:2435`, beside `extraColliders :2441`

```js
// --- spec only: web/game.js after :2435 ---
let worldGen = 0;                 // 0 = pre-install; +++ ONLY at site A (after :3437)
let mergedGen = 0;                // OG-1 merged stamp; 0 = no completed merge this load
const worldLoadId = ((performance.timeOrigin | 0).toString(36) + '.' +
  Math.random().toString(36).slice(2, 8));   // once per eval; identity only, never ordered/compared arithmetically
```

Epoch state (`collVersion/collBuiltVersion=-1`, collepoch §2.1) sits in the same
hunk but is S1-owned — shown in §2.2 sibling lines only. `worldGen` is a module
`let`, never `town.worldGen` (the data object is probe-handed whole `:2452`) and
never a bare `__rsw.worldGen` number (snapshot-freeze trap, collepoch §3.3).
No storage writes anywhere in this spec.

### 2.2 The single bump — site A, after `:3437`

```js
  town.buildingBB = town.buildings.map(pts => { /* …unchanged :3428-3437… */ });
  worldGen++;                          // GEN: exactly here
  mergedGen = 0; mergeDone = false;    // OG-1 sibling (stamp form preferred, §3.1)
  collVersion++;                       // S1 site A sibling
```

Why here, not entry (`:3382`) or return (`:3842`): entry-bump claims a generation
whose install then throws before `:3427` while the old pair stays live (old gen
must survive, onceguard §1 row 4); return-bump misses consumers between install
and return (`bGrid` merged-mirror fold `:3445-3464`, `findDowntown` spawn) and
misses rectsgate's early abort return (§5). At `:3437` the pair is complete,
synchronous, and every downstream reader in the same stack sees the new gen/epoch.

### 2.3 Generation vs epoch (the relationship, pinned)

- `worldGen` bumps ⟺ pristine install completed (site A only). `collVersion`
  bumps at A, B, C. So gen-bump ⇒ epoch-bump, never conversely.
- Both monotonic in-page, never reset except module re-eval. Pair
  `(worldGen, collVersion)` is lexicographically monotonic per load.
- Epoch equality (same load) ⇒ pair unchanged since that epoch — sufficient for
  cache validity, because A bumps it. Generation adds what epoch cannot say:
  *which* pristine lifetime content belongs to, and whether merge is still owed.
- Within one gen, epoch may advance many times (B + every C). Across gens epoch
  never repeats in-page, so caches never need gen as a key — only as audit data.

## 3. Consumers

| Consumer | Keys on | Generation's role |
|---|---|---|
| **3.1 `mergeDone` reset (OG-1)** | **Generation stamp**: guard refuses when `mergedGen===worldGen && worldGen>0` (derived `done`, og §3.5's `mergeDone=false` at A retained only if OG lands verbatim first — then assert `mergeDone ⟺ mergedGen===worldGen` in probe). Completed merge (§3.3 of onceguard) sets `mergedGen=worldGen` after tail restore + single epoch bump; refusal (done/null/empty) moves counters only. Replaces OG's proposed `mergeGen` — **one counter, never both** (R4) | Primary consumer; the reason gen exists |
| **3.2 `collGrid` validity (S2)** | **Epoch only**: `collBuiltVersion!==collVersion ⇒ buildCollIndex()` (collgrid §2.4), adopt-after-build. Building on gen instead would serve pre-merge/pre-tail grids inside gen 1 forever (B/C don't bump gen) — the exact stale-index bug S1 exists to prevent | Audit only: builder records `collBuiltGen=worldGen`; probe asserts `collBuiltGen<=worldGen`, and `collBuiltGen<worldGen` implies epoch also moved at A (dirty precedes any read) |
| **3.3 Enclosure / rebuild signature (S3/S4)** | **Epoch prefix**: guard sig `collVersion\|site.id\|serialize{hp}\|gates` (collepoch §3.2), stored post-prune/post-bump at `:4610`; enclosure sig gains the same epoch prefix + hook there (enclshadow §2.5 shape). Pure geometry (serialize+gates) is gen-independent — A/B replacement with unchanged pieces must still miss the *rebuild* guard (tail re-append, collepoch E4) and does, via epoch | Optional suffix on the *logged/probe* copy of the sig (`loadId:gen:epoch\|…`) for cross-load log identity; internal compare stays epoch+content. Gen alone in the guard key would never miss on B/C — wrong |
| **3.4 Placement snapshot (P0)** | **Field, not key**: stash just before `return {cx,cy}` (`:3842`) gains `gen: worldGen` and bumps snapshot `v:1→2` (placementsnap §2.1 field list otherwise unchanged; read-only, no `rnd()`/`forNear`). Re-entry overwrites the string; `gen` distinguishes current-install snapshot from a stale prior-gen one still being polled | `loadId` stays **outside** the compared string (random per load would break baseline=candidate byte identity, placementsnap §5); harness reads it separately to count sub-steps (§5) |

Raw-bypass caveat inherited unchanged: `__rsw.base` direct mutations move neither
counter (collepoch risk 5) — generation does not fix bypass blindness; the S3
sig catches it via `serialize()` on the next wrapper call.

## 4. Probe exposure

One canonical accessor beside the S1/OG probes (initBase/`__rsw` assign region,
`:2451` family — exact assign site at landing), function form, fresh JSON-safe
object per call:

```js
// --- spec only ---
window.__rsw.worldState = () => ({
  loadId: worldLoadId, gen: worldGen, mergedGen,
  mergeDone: worldGen > 0 && mergedGen === worldGen,
  epoch: collVersion, builtEpoch: collBuiltVersion, builtGen: collBuiltGen,
  dirty: collBuiltVersion !== collVersion,
  buildings: town.buildings.length, buildingBB: town.buildingBB.length,
  tail: baseTailPolys.length });
```

`collState()` (S1) and `mergeState()` (OG-1) gain `gen/loadId` fields as
projections — fixtures already reading those get provenance without a third
poll. Pre-install reading: `gen=0, mergedGen=0, epoch=0, builtEpoch=-1,
dirty=true` (the `-1` sentinel is load-bearing: `built=0` would falsely validate
the empty pre-install pair). Per-frame calls are forbidden (length reads are
cheap, but probe contract is per-event/per-poll).

### Reload semantics — gen 0 collisions?

Module re-eval (hard/soft reload, navigation, new tab) resets `worldGen/
collVersion/mergedGen=0`, `collBuiltVersion=-1`, `collGrid=null`, enclosure cache
empty, `__rsw` recreated (`:286`). **In-game: no collision.** Every stamp's
consumers live in the same realm and die together; `gen=1` after reload validates
nothing stale because `built=-1≠epoch@0` and caches start empty.

**Cross-load: yes, gen alone collides** — `gen=1, epoch=1` in every load. That
matters exactly where stamps leave the realm: probe logs, harness pollers,
rectsgate sub-steps (§5), persisted anything. Fix is identity, not persistence:
compare `(loadId, gen, epoch)` triples, never gen/epoch alone across loads.
Deliberately **not** seeded from `sessionStorage`/`localStorage`: persisting gen
would (a) make the rectsgate-degraded second load read `gen=2` (fixtures expect
first-install `gen=1`), (b) collide across tabs sharing storage, (c) require a
boot-increment policy racing the retry marker. `loadId` (timeOrigin+random,
minted at eval, Safari-safe with the `Math.random` fallback shown) separates
loads and tabs with zero storage and zero ordering semantics.

## 5. Interaction with rects-race reload-once (rectsgate G1/G2)

Rectsgate (spec at `726782d`, unlanded; gate after bGrid fill — HEAD `:3464`,
snapshot `fcMeta :3465`) aborts an invalid build with `{rectsGate:'reload'}` →
boot sentinel → one `location.reload()` (marker `sessionStorage rsw.rectsRetry`
and/or `?rectsRetry=1`) → second load proceeds valid or degraded. Interactions:

1. **Ordering**: install A (`:3437`) precedes the gate point (`:3464`). An aborted
   build therefore *does* bump gen/epoch in the dying realm — harmless (realm
   dies, no merge runs, sentinel returns before `initSurvival/initBase`, and
   nothing persisted the bump). Pin: abort skeleton meta may include
   `{gen, loadId}` **snapshotted at the gate point** (rectsgate's own
   snapshot-at-decision rule); a late rects fetch flipping `rectsSource` later
   must not rewrite gen/loadId either.
2. **Second load is `gen=1` again** (valid or degraded). Degraded signature is
   `gen=1, epoch=1 (A only), mergedGen=0, rectsGate.status='degraded'` — same
   numerals as a valid load's pre-merge instant. Validity is therefore
   `status`, never gen; harness must key on `(loadId changed) + status`, and
   count the reload as one attempt sub-step (rectsgate §Probe poll amendment),
   discarding any stamp from the prior `loadId`.
3. **No coupling to the marker**: generation never reads/writes
   `rsw.rectsRetry`. The marker survives reload by design; gen resets by design;
   conflating them (e.g. deriving gen from marker presence) breaks both.
4. **Snapshot**: aborted path returns before the `:3842` stash, so
   `placementSnapshot` stays absent in the dying realm — pollers treat
   missing-snapshot + `loadId` change as the sub-step signal (placementsnap
   §3.1). On the degraded second load the stash writes normally with `gen=1`;
   driver labels it invalid-by-status, never compares it as a valid baseline.
5. **Order tolerance**: if G1/G2 land first, GEN adds `gen/loadId` to the gate
   meta additively; if GEN lands first, the gate reads them read-only. Neither
   blocks the other — but the merged hunk region (`:3437`…`:3465`) wants one
   combined landing or sequential landings, never interleaved edits.

## 6. Top risks

| # | Risk | Mitigation / evidence |
|---|---|---|
| R1 | **Gen used as a cache key** (collGrid/enclosure keyed on gen): B/C mutate the pair inside gen 1 → permanently stale grid, or S3 sig never misses on B → tail never re-appended (collepoch E4 trap) | §2.3/§3 pin epoch as sole validity key; GN5/GN6 fixtures fail any gen-keyed variant |
| R2 | **Cross-reload stamp equality** (`gen=1/epoch=1` every load): harness/poller accepts a pre-reload stamp as current, worst on rectsgate's self-reload | §4 `(loadId,gen,epoch)` triples; GN8; in-game realms are safe by construction |
| R3 | **Bump misplacement** (entry or return): entry survives a pre-install throw with old pair live; return misses rectsgate abort + mid-build readers | §2.2 single point after `:3437`; GN4 fault-injection fixture |
| R4 | **Duplicate counters**: OG's `mergeGen` + `worldGen` both live, diverging by one landing order | §3.1: OG's `mergeGen` *is* renamed to `worldGen` (delete, don't alias); GN10 grep asserts `mergeGen` 0 hits, exactly one `worldGen++` |
| R5 | **Persisting generation** to storage: degraded reload reads gen 2, tabs collide, marker policy entangles | §4: never persist; `loadId` covers identity. Session:`rsw.rectsRetry` stays rectsgate-only |
| R6 | **Snapshot breakage**: putting random `loadId` (or bumping `v` uncoordinated) inside the byte-compared string fails every placement identity run for non-placement reasons | §3.4: `loadId` outside string, `gen` inside as `v:2` field; both loads' first-install snapshots legitimately share `gen=1` |
| R7 | **Missed future install site**: a new wholesale `town.buildings=` outside A/B/C bumps neither counter (epoch's known limit, collepoch risk 1) — generation inherits it | Grep contract (§1) re-run in review; `worldState()` length-vs-snapshot divergence is the runtime detector. No self-detection claimed |

## 7. Slice order vs epoch S1 / onceguard OG

| Slice | Content | Depends on |
|---|---|---|
| **P0** (placementsnap, pre-existing) | Snapshot stash v1 at `:3842`. If GEN lands first, stash is born v2 with `gen` — coordinate once, don't bump twice | Nothing |
| **GEN-1** | §2.1 state + §2.2 bump + `worldState()` probe. Zero behaviour change (no consumer reads gen for validity yet); safe alone, any time | Nothing. Preferred combined with S1+OG-1 (one `:3437` hunk, three owned lines) |
| **S1** (collepoch) | `collVersion` + bumps A/B/C + `collState()` | Independent of GEN-1; order between them free, combined landing preferred (same A-site line cluster) |
| **OG-1** (onceguard) | Guard + tail strip/restore + counters; its `mergeGen` collapses into `worldGen` (§3.1), `mergeDone` derived from `mergedGen` | Nothing (GEN-1 naming only); **before** any late-rects retry hook (onceguard R1) |
| **S2** (collgrid) | `collGrid` + `collBuiltVersion` consumer; adds audit-only `collBuiltGen` | S1 proven |
| **S3/S4** (guard/enclosure sig) | Epoch-prefix sigs at `:4610` | S1+S2 proven (collepoch order) |
| **G1/G2** (rectsgate) | Gate + reload-once; meta gains `gen/loadId` snapshots, poll keys on `loadId+status` | Independent; land before census driver relies on sub-step counting (rectsgate §Slice order) |

Binding constraints only: no consumer keys validity on gen (R1); no duplicate
merge counter (R4); S3/S4 never ship without S1's epoch (collepoch verdict);
OG-1 before OG-3 late-retry (onceguard). GEN-1 itself may land before/after/with
S1 and OG-1 — the combined `:3437` cluster is the recommended form.

## 8. Proof bar (binding; observables via `worldState()`, `collState()`, `mergeState()`, snapshot)

Carried bars unchanged: placementsnap §5 (legs 1–5), collepoch E1–E10,
onceguard DM1–DM8 (with `mergeState().gen ≡ worldGen`), collgrid §5 Legs 1–3,
rectsgate P1–P7. Generation-specific:

| # | Scenario | Pass |
|---|---|---|
| GN1 | Boot fresh load | Pre-merge: `gen=1, mergedGen=0, mergeDone=false, epoch=1, dirty=true` (post-S1). Post-merge: `gen=1` unchanged, `mergedGen=1, epoch=2, dirty` until first grid build |
| GN2 | Merge (B) then place/C (C) within gen 1 | Each: `gen` delta **0**, `epoch` delta exactly +1 per completed call (refusals/early-return delta 0). Any gen move on B/C = FAIL |
| GN3 | `buildWorld` re-entry (probe, same data) → merge again | `gen=2, epoch+1 (A), mergedGen=0` reset then `=2` post-merge; snapshot string carries `gen=2` (prior `gen=1` string detectable as stale); merge allowed (onceguard DM5) |
| GN4 | Fault injection: re-entry `buildWorld` throws **before** `:3427` (stubbed data) | `gen/epoch/mergedGen/done` all unchanged, old pair still live, `pushOut` still hits old footprints. Entry-bump variants FAIL this |
| GN5 | Post-S2: build grid → merge B → place C, all gen 1 | `dirty=true` after each (epoch moved, `builtGen` still 1); next `pushOut` rebuilds exactly once per bump, `builtEpoch===epoch` after |
| GN6 | Collepoch E4 shape (place → C → forced B → C, pieces unchanged) | S3 sig misses on epoch despite same gen+serialize; tail re-appended. Gen-keyed sig variants FAIL |
| GN7 | Placement snapshot across reloads | Core strings byte-identical baseline↔candidate and load↔load (both `gen=1`, `loadId` excluded); harness reports distinct `loadId`s and never treats string equality across loads as same-install evidence |
| GN8 | Rectsgate P2/P3 shapes (delayed/blocked rects) | Load 1: `gen=1, status='reload-pending'` (abort meta snapshotted). Load 2: new `loadId`, `gen=1` again, `status ∈ {valid, degraded}`; total loads exactly 2; driver counts sub-step by `loadId`, accepts no gen-1 stamp from load 1 as load-2 evidence |
| GN9 | Manual reload mid-session (no marker) | New `loadId`, `gen` restarts `0→1`, caches empty/`dirty=true` pre-first-build; no stamp from the dead realm validates |
| GN10 | Static audit | Exactly one `worldGen++` site (after `:3437`); `mergeGen` 0 hits in `web/`; bare `__rsw.worldGen =` 0 hits; `town.buildings/buildingBB` writes only A/B/C (§1 grep re-run) |

Plus: GEN-1 alone is phone-invisible (probe-only, no consumer); phone Safari
acceptance attaches to the first behaviour-touching consumer (S2 default flip /
rectsgate UX), desktop/headless is supporting evidence only — carried rule, not
re-litigated here.

---
Skipped: browser/device run and any code change (cloud/light lane, per brief);
no replica re-run (counts + site lines re-grepped at HEAD). Risk the owner must
know: **generation is provenance, not validity — the day any cache keys on
`worldGen` instead of `collVersion`, B/C mutations go silently stale inside a
generation (R1/GN2/GN5), and the day anything persists gen to storage, every
load becomes gen 1 forever-or-monotonic-by-accident across tabs and reloads
(R2/R5). Land GEN-1 with S1+OG-1's line cluster or not at all in pieces.**
