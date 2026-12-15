# SWARM3 — WeakMap TOPOLOGY-CACHE GUARD SPEC (PH-S1 hardening) (2026-12-14, HEAD `33ca7a0`)

Scope: junction `rogersville-world/` only, HEAD verified `33ca7a0`
(`git rev-parse --short` + log). CLOUD/LIGHT: **no browser, no code edits** —
diff snippets below are proposals, **NOT applied**. This is the guard clause
set for the pose-hash seam's rig-topology cache (rigcache lane;
`SWARM3_20261214_rigcache.md` Guards 1–4, `SWARM3_20261214_posehashseam.md`
§4.2/§4.3). Grep at HEAD over `web/game.js`: `poseHash|rigState|_poseCache|WeakMap`
= **0 hits** — the seam does not exist yet, so there is no live bug; this spec
fixes the shape PH-S1 must land with.

## Verdict: GO as a PH-S1 amendment — land WG-1…WG-4 inside the PH-S1 commit

posehashseam §4.2.1 already states the guard in prose (`!rig || !rig.mixer ||
!rig.rider || !rig.root` → `no-skeleton-rig`), but its §4.3 snippet is not
landable verbatim: it calls `_poseTarget(type)` and reads `t.bones`/`t.layout`/
`t.skinned`, yet never defines `_poseTarget` and never reads `_poseCache`.
Landing §4.3 alone throws `ReferenceError` on first probe. WG-3 below supplies
that missing function with the guard baked in. The four guards:

1. **WG-1 null-guard before any WeakMap op** — `!rig.rider` return precedes
   `_topoCache.get/set` *and* the traverse (§3.1).
2. **WG-2 topology-only entry** — `{skeleton, bones, layout, skinned, build}`
   (+ optional census `otherDiff`); never hash/elements/mixer/actions (§3.2).
3. **WG-3 per-call target resolution** — `_poseTarget(type)` re-reads
   `player.vehType || player.type` at every call; no cached "current" (§3.3).
4. **WG-4 swap self-invalidation, asserted via `build`** — new rider Group ⇒
   cache miss ⇒ `build` increments; asserted, never manually invalidated (§3.4).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Rider identity | The `THREE.Group` stored as `rig.rider` — the WeakMap key. `null` on procedural cars + GLB-missing rigs, hence WG-1. |
| Topology entry | Cache value: skeleton ref, bone-array ref, layout digest, skinned count, build id. Built once per rider identity by one traverse. |
| Build id | Monotonic counter stamped on each entry at construction and returned by `poseHash`; makes miss/rebuild observable to proofs without exposing object refs. |
| Default target | `rigs[type \|\| player.vehType \|\| player.type]` resolved **per call**. The only live writer of `vehType` is `setVeh` (`:3990`). |
| No-skeleton sentinel | `{error:'no-skeleton-rig'}` return for resolver-null rigs. A return value, never a throw, never a type-keyed negative cache entry. |
| Illegal key | `null` as a WeakMap **set** key (throws `TypeError`); `get/has` tolerate it, so the trap fires on the miss path's `set`, not the lookup (§3.1). |

## 1. Rig-identity audit (`web/game.js`, HEAD `33ca7a0`, re-verified this pass)

| # | Site | Lines | Identity fact the guard relies on |
|---|---|---|---|
| I1 | Procedural `makeRig` — skate/bike rider | `:805-809`, `:819-823` | Non-null Group, but Kit-built (no `isSkinnedMesh`, no `mixer` field). Passes the `rider` half of WG-1, fails `!rig.mixer` — sentinel before cache. |
| I2 | Procedural `makeRig` — cars | `let rider = null` `:784`; else-branch `:837-857` never assigns; return `:861` has **no `mixer`/`actions`/`currentAnim`** | **`rider=null` on car/pickup/suv (+ variants via `:925`)** — the illegal-key trap. Boot rigs `:865-869` are procedural until GLBs land. |
| I3 | `makeGlbRig` template-missing | `let rider = null` `:1013`, `mixer=null` `:1111`, ladder `:1113`, assign-only-if `:1114-1121`, rig literal `:1123-1124` | **Second `rider=null` class**: GLB vehicle, no rider template. WG-1 catches it identically; `rigState` must still answer (no WeakMap there). |
| I4 | `buildGlbRider` (shared by I5/I6) | Group `:982`, clone `:988`, mixer `:993`, actions `:994-999` | Every GLB build mints a **new** Group ⇒ new WeakMap key. `riderClone` returned `:1000` but dropped by both callers (`:1115-1118`, `:1200-1204`) — no rig exposes a skeleton; traverse at cache-build is the only route. |
| I5 | `swapRiderVariant` | skip `!rig.glb \|\| !rig.rider` `:1193`, teardown `:1198-1199`, **`rig.rider = built.rider` `:1202`**, mixer/actions `:1203-1204` | The only `.rider =` assignment in the file (grep-confirmed). Replacement mutation ⇒ self-invalidation (WG-4). `prevTS=0` wart `:1210` is playback, not cache. |
| I6 | `initPlayerVehicles` upgrade | `fresh = makeGlbRig(type)` `:1158`, `scene.remove(old root)` `:1159`, **`rigs[type] = fresh` `:1160`** | Whole-rig replacement ⇒ fresh rider (I4). Only path resurrecting a rider-less GLB rig (I3) — a type-keyed negative cache would block it forever (§2, R3). |
| I7 | Skeleton remap | `cloneSkinnedScene` `:965-976`, `new THREE.Skeleton` `:972-973` | Build-time only, before first probe. Entry-validity check `entry.skeleton.bones === entry.bones` can therefore never fire today; kept as the cheap tripwire against a future in-place remap. |
| I8 | `setVeh(type)` | refusal return `:3988`, **`player.vehType = type` `:3990`** (+ `player.type` `:3991`), all-rigs loop `:4011-4015` (visibility/emote only) | **Target switch, zero rider mutation.** Refused swaps (survival) return before `:3990`, so per-call resolution correctly stays on the old rig. A cached default target would sample the previous rig here — the false-green class (WG-3). |
| I9 | In-place pose writers | `playClip` `:1169-1179`; tick guard `!rig \|\| !rig.mixer \|\| dt<=0` `:1454`, mixer updates `:1463,:1471,:1478,:1512`; rider lean `:6632-6637,:6644-6648` (already `if (rig.rider)`-guarded) | Same identity, same skeleton, changing pose. Topology cache stays valid; anything beyond topology in the entry goes stale (WG-2). Guard pattern at `:1454`/`:6632` is the house style WG-1 mirrors. |
| I10 | Probe surface already exposed | `window.__rsw` `:286`, `rigs` ref `:2451-2454`, `startEmote` `:1446` | Seam attaches to the same object; runner reaches `rigs[type].mixer` for the manual lane. No new namespace needed. |

Complete inventory check (grep this pass): `.rider =` only `:1202`;
`rigs[…] =` only `:925` (procedural fill) and `:1160` (I6). No other identity
writers exist to invalidate against.

## 2. Guard spec (diff-ready, NOT applied)

Placement: the whole WG block lands where posehashseam §3 puts the seam —
immediately after `tickPlayerAnimations`' closing brace (`:1513`, before the
Kenney-cars banner `:1515`; re-grep anchors at apply time). The diff below
**supersedes** posehashseam §4.2 prose and patches its §4.3 return shape.

### 3.1 WG-1 — null-guard placement (before get, traverse, and set)

```diff
+// --- PH-S1 seam guards WG-1..WG-4 (weakguard spec) ---
+const _topoCache = new WeakMap();   // rider Group -> topology entry ONLY (WG-2)
+let _topoBuildSeq = 0;              // WG-4 observability; probe-only
+function _poseTarget(type) {
+  const key = type || player.vehType || player.type;   // WG-3: fresh per call
+  const rig = rigs[key];
+  // WG-1: BEFORE _topoCache.get/set and before any rig.rider traverse.
+  // rider===null (procedural cars :784, GLB-missing :1013/:1113): .get would
+  // merely miss, but the miss path's .set(null, entry) throws TypeError.
+  if (!rig || !rig.rider || !rig.mixer || !rig.root) return null;
+  let entry = _topoCache.get(rig.rider);
+  if (entry && entry.skeleton.bones !== entry.bones) entry = null; // remap tripwire
+  if (!entry) {
+    let skeleton = null, skinned = 0;
+    rig.rider.traverse(o => {
+      if (o.isSkinnedMesh && o.skeleton && o.skeleton.bones.length) {
+        skinned++; if (!skeleton) skeleton = o.skeleton;
+      }
+    });
+    if (!skeleton) return null;     // no cache-set on miss: no negative caching (R3)
+    entry = { skeleton, bones: skeleton.bones, layout: _poseLayout(skeleton.bones),
+              skinned, build: ++_topoBuildSeq };
+    _topoCache.set(rig.rider, entry);
+  }
+  return { key, rig, entry, bones: entry.bones, layout: entry.layout,
+           skinned: entry.skinned, build: entry.build };
+}
```

Rules the diff encodes: (a) the guard line is a single `||` chain — internal
order is irrelevant because none of its terms touches the WeakMap; what is
forbidden is moving `_topoCache.get` above it. (b) `!rig.mixer` also catches
I1's non-null-but-skeletonless procedural skate/bike riders before any
traverse. (c) A traverse miss returns `null` **without** `_topoCache.set` —
negative caching by rider would be safe (identity never gains a skeleton in
place) but is skipped: probe-only cost is one traverse per call on such rigs,
and omission removes R3 by construction.

### 3.2 WG-2 — topology entry shape (whitelist)

| Field | Source | Why it may live in the entry |
|---|---|---|
| `skeleton` | first `isSkinnedMesh.skeleton` (`:972` remap output) | Anchor for the bones-array identity tripwire. |
| `bones` | `skeleton.bones` **by reference — never `.slice()`/copy** | Identity check `entry.skeleton.bones === entry.bones` is meaningless on a copy (always false ⇒ rebuild every call, proof noise). Live iteration reads current bones. |
| `layout` | `_poseLayout(bones)` (posehashseam §4.3, FNV over names in skeleton order) | Digest captured at build; catches reorder/remap distinctly from pose drift. |
| `skinned` | traverse count | Census tripwire for multi-skeleton templates (v1 hashes first skeleton only). |
| `build` | `++_topoBuildSeq` | WG-4 proof observability. Topology metadata, not pose. |

**Forbidden in the entry:** `hash`, `elements`, any `matrixWorld` snapshot,
`mixer`, `actions`, `currentAnim`, `time/timeScale/paused`, and the rig type
key string (keying by type is the K1 hazard; storing it invites it). Hash and
elements are recomputed from live `matrixWorld` per `poseHash` call
(posehashseam §4.3 unchanged); `rigState` reads live `rig.actions` per call.
Optional `otherDiff` (skeleton-name mismatch census, posehashseam §4.2.3) is
the only permitted addition, and only as census data.

### 3.3 WG-3 — per-call target resolution (kills the `setVeh` false-green)

```diff
 function poseHash(type) {
-  const t = _poseTarget(type);              // posehashseam §4.3 (undefined there)
+  const t = _poseTarget(type);              // WG-3: defined §3.1, called EVERY call
   if (!t) return { error: 'no-skeleton-rig' };
   ...
   return { hash: ..., layout: t.layout, bones: t.bones.length,
-           skinned: t.skinned, elements };
+           skinned: t.skinned, build: t.build, elements };   // WG-4 surface
 }
```

Contract: no module-level `let _curRig/_curKey/_curEntry` may exist; the
default target is whatever `player.vehType || player.type` reads **at call
time**. Consequences: `setVeh('bike')` (I8 `:3990`) moves the default on the
next call with zero cache work; a refused `setVeh` (`:3988`) correctly does
not; explicit `poseHash('car')` after switching returns the car rig's entry
whether or not it is visible/current (inactive = last-bound pose, legal and
stale-by-design — proofs must either bind first or assert identity fields,
never read it as live pose). `rigState(type)` uses the same fresh-key line
(posehashseam §4.4) but never touches `_topoCache` — it stays meaningful on
procedural rigs.

### 3.4 WG-4 — swap invalidation asserts (self-invalidating, build-observed)

No `delete`, no invalidate API, no version counter on the rig: I5/I6 mint new
Groups (I4 `:982`), so the old entry dies with the old rider. The assertable
surface is `build`:

- Same type, `swapRiderVariant(A→B)`: `poseHash(type).build` **increments
  exactly once**; `layout` may stay identical (variant templates may share
  bone names/order) — asserting a layout *change* on swap is a proof bug
  (false red), asserting build change is the correct tripwire.
- `setVeh` away-and-back: `poseHash(type).build` for the explicit type is
  **unchanged** (identity untouched, I8); `poseHash().build` equals
  `poseHash(player.vehType).build` on every call (WG-3 proof).
- Emote/bail/playClip churn (I9): `build` and `layout` identical, `hash`
  changes — proves WG-2 (topology frozen, pose live).
- Remap tripwire (`entry.skeleton.bones !== entry.bones`): no live path
  (I7); if a future in-place remap appears, the entry rebuilds and `build`
  increments — that increment is the alarm, not a silent pass.

## 3. Top risks

| # | Risk | Sev | Mitigation |
|---|---|---|---|
| R1 | Guard lands after `_topoCache.get` (or traverse first): miss path reaches `.set(null,…)` (I2/I3) → `TypeError` in probe; or crashes on `null.traverse` | **High** | WG-1 single guard line before both ops; proof row P1 calls `poseHash` on a procedural car explicitly. |
| R2 | Default target cached at first resolution → post-`setVeh` samples hit the previous, invisible, unticked rig: freeze proof false-green | **High** | WG-3; proof row P3 asserts default==explicit per call across a `setVeh` cycle. |
| R3 | Type-keyed (or rider-keyed negative) cache: boot-procedural car sampled first ⇒ GLB upgrade (I6) never hashes → vacuous green | Med | Key is rider identity only; no set on miss (§3.1c); no-GLB ⇒ lane-invalid exit 2, never pass (posehashseam R5). |
| R4 | Entry creeps beyond topology (hash/actions/mixer captured during PH-S1→S2 edits) → I9 churn goes stale silently | Med | WG-2 whitelist; proof row P5 (emote/bail: layout same, hash moves) + grep of the entry literal. |
| R5 | `bones` stored as a copy → identity tripwire always fires → rebuild every call; WG-4 asserts read as permanent invalidation | Low | §3.2 no-slice rule; P4 asserts build *stability* across non-swap calls, which a copy would fail loudly. |
| R6 | Proof asserts layout-change on swap; variants share layout ⇒ false red misread as cache failure | Low | §3.4: build is the swap assertion, layout is a may-change field. |
| R7 | Anchor drift by apply time (batch commits move lines; posehashseam was written against `52dbde2`+uncommitted batch4) | Low | Re-grep `tickPlayerAnimations\|swapRiderVariant\|let rider = null` at apply; anchor on `:1513` closing brace, re-verified I1–I10 at `33ca7a0` here. |

## 4. Slice order vs posehashseam PH-S1

WG is **not a separate slice** — the seam does not exist at HEAD, so there is
nothing to patch retroactively. Order:

| Step | Content | Gate |
|---|---|---|
| **PH-S1+WG** (one commit) | posehashseam §4 block after `:1513`, with §3.1–3.4 above replacing its §4.2/§4.3 `_poseTarget` gap and adding `build` to the return. Own commit, revertible alone; reverting it removes WG wholesale. | §5 rows P0–P2 (static + smoke). |
| **PH-S2** (manual runner) | posehashseam PH-S2 rows **plus** WG proof rows P3–P5 as named cases (`setVeh` cycle, swap build increments, emote/bail topology-vs-pose). Green-expected at HEAD+PH-S1 via the manual lane (`__rsw.rigs` `:2451-2454`). | P3–P6; two consecutive runs identical. |
| **PH-S3** (gate lane) | Unchanged from posehashseam: attaches to tickgate S3; WG proof rows re-run post-S3, pre-S3 red baseline recorded first. | posehashseam §7.3. |

If a PH-S1 branch without WG already exists elsewhere, WG lands as its own
small follow-up commit **before** PH-S2 is written — never after tickgate/
resetplay, whose boundary rows (rigcache §1d V2/V3) would otherwise be
measured through an unguarded cache. Do not fold WG into the tickgate S3
commit (posehashseam §6 separation rule).

## 5. Proof bar (landing-time, none executed here — CLOUD/LIGHT)

- **P0 static:** grep `poseHash|rigState|_topoCache` confined to the seam
  block + two `__rsw` assignments; the WG-1 guard line precedes the first
  `_topoCache.get` line in file order; no `let _cur` target cache; entry
  literal fields ⊆ WG-2 whitelist; no `mixer.update` inside the seam.
- **P1 smoke (the R1 row):** `poseHash('car')`/`('pickup')`/`('suv')` on
  procedural rigs (I2, `rider=null`) and `poseHash('skate')` procedural (I1)
  all return `{error:'no-skeleton-rig'}`, zero console errors; `rigState()`
  returns its §4.4 shape on the same rigs.
- **P2 no-throw sweep:** `poseHash()` (default) and `poseHash(<each type>)`
  before GLB load, after GLB load, and after a failed-template rig (I3) —
  sentinel or real hash, never an exception, never exit-by-crash.
- **P3 WG-3:** freeze on bike → `setVeh('car')` → for 3 consecutive calls
  `poseHash()` deep-equals `poseHash('car')` (incl. `build`), and
  `poseHash('bike').build` unchanged; refused-`setVeh` case: default stays
  on the pre-refusal type.
- **P4 WG-4 swap:** ≥2 GLB rig types × variants A→B→A: `build` increments
  exactly once per swap, never on repeated samples; `layout` recorded but
  asserted only as stable-or-changed-per-template, not required to change.
- **P5 WG-2:** `startEmote('EmoteWave')` and skate `bail()` from frozen
  states: `build`/`layout` identical before/after, `hash` changes,
  `rigState.currentAnim` reflects the new clip.
- **P6 vacuous-green guard:** P3–P5 with no GLB rig loaded ⇒ lane-invalid
  (exit 2), never pass. Two consecutive PH-S2 runs identical in statuses,
  Tier-A deltas (0), and build sequences.

Skipped/not checked: no browser/runner execution (CLOUD/LIGHT) — all rows are
the landing bar; GLB template bone parity across variants A–E (census row,
PH-S2); ped skeletons (out of scope, never `rigs`); `three.module.js`
internals beyond the WeakMap-set semantics cited in WG-1.

End: skipped — browser execution, any code application (snippets NOT
applied). Risk to know: the spec's load-bearing claim is that posehashseam
§4.3 as written cannot land (undefined `_poseTarget`, unread cache) — if a
parallel PH-S1 draft already defines `_poseTarget` differently, diff §3.1
against it line-by-line before merging; a variant that resolves the target
once, copies `bones`, or sets on miss silently reintroduces R1/R2/R5.
