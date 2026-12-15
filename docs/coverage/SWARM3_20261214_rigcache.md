# SWARM3 — RIG CACHE INVALIDATION AUDIT (2026-12-14, HEAD `33ca7a0`)

Scope: junction `rogersville-world/` only, verified HEAD `33ca7a0` (`git rev-parse` +
log). CLOUD/LIGHT: **no browser, no code edits** — audit of live `web/game.js`
mutation paths against two *proposed, unlanded* designs: the pose-hash seam
(`SWARM3_20261214_posehashseam.md` §4.2, WeakMap keyed by `rig.rider`) and
mixerleaks/resetplay `resetPlayback` (`SWARM3_20261214_mixerleaks.md` M2,
`SWARM3_20261214_resetplay.md` §2). Grep over `web/game.js` at HEAD:
`poseHash|rigState|resetPlayback|update(0)` = **0 hits** — neither cache nor
helper exists yet, so there is no live staleness bug; this audit checks whether
the designs' invalidation assumptions hold against every real path.

## Verdict: CONDITIONAL GO — WeakMap-by-`rig.rider` is sound *if* the seam obeys four guards

The brief's premise checks out exactly: `swapRiderVariant` assigns a brand-new
rider Group at `web/game.js:1202`, and `makeGlbRig` drops `riderClone`
(`:1115-1118` keeps only `rider/mixer/actions`; rig literal `:1123-1124` has no
`riderClone` field — same drop in swap `:1200-1204`). Only **two** live paths
replace rider identity, and both mint a new Group, so a WeakMap keyed by
`rig.rider` self-invalidates on both. Every other path mutates in place under
the same identity — safe for a *topology* cache (skeleton/bones/layout), unsafe
only if the cache also stores pose, hash, action refs, or playback state.

Guards (all required at PH-S1 landing):

1. Resolve `rigs[type || player.vehType || player.type].rider` **fresh per
   call**; never cache "current rider" (defeats `setVeh`, §3-S2).
2. Cache **topology only** — `{skeleton, bones, layout, skinned}` as in
   posehashseam §4.2. Hash/elements recomputed from live `matrixWorld` per call;
   `rigState` reads live `rig.actions`/`currentAnim` per call (§3-S3/S4).
3. Guard `!rig.rider` (procedural cars + GLB-no-template rigs have `rider=null`)
   **before** any WeakMap access — `null` is not a legal WeakMap key (§3-S5).
4. Never key by rig type or variant letter (posehashseam §4.2 already forbids).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Rider identity | The `THREE.Group` object stored as `rig.rider` (GLB: built `:982`; procedural skate/bike: `:805`/`:819`; procedural cars: `null`). The proposed WeakMap key. |
| Replacement mutation | A path that assigns a *new* rider Group (or a whole new rig). Old cache entry dies with the old key. |
| In-place mutation | Pose/playback/transform writes under unchanged rider identity. Topology cache stays valid; pose values change. |
| Topology cache | Proposed WeakMap value: skeleton ref, bone array, layout digest, skinned count. Built by one traverse of `rig.rider` per identity. |
| No-skeleton rig | Procedural rigs (no `mixer`/`actions` fields at all, `:861`) and GLB-missing rigs (`rider/mixer=null, actions={}`, `:1111-1124`). Seam must return `no-skeleton-rig`, never throw. |
| Hard boundary | `setVeh`/`startRun`/`quitToTitle` — the proposed `resetPlayback` call sites (resetplay §2.2). In-place `paused`/`timeScale` writes on live actions. |

## 1. Mutation-site inventory (`web/game.js`, HEAD `33ca7a0`)

### 1a. Replacement — new rider identity (WeakMap self-invalidates ✓)

| # | Site | Lines | What happens |
|---|---|---|---|
| R1 | `swapRiderVariant(variant)` | `:1188-1218`; teardown `:1198-1199`, build `:1200`, assign `:1202-1204` | `stopAllAction()` on old mixer, old rider removed from parent, **new Group** (`buildGlbRider :982` → new `riderClone :988`, new mixer `:993`, new actions `:994-999`) added to `rig.deck`/`rig.lean` (`:1201`), `rig.rider/mixer/actions` reassigned together, `currentAnim=null` (`:1205`), clip-preserving restore `:1206-1210`. Loops **all** rig types (`:1191`), skips `!rig.glb \|\| !rig.rider` (`:1193`). Synchronous, no `await` — no probe can observe a torn `rider`-new/`mixer`-old state. |
| R2 | `initPlayerVehicles()` boot upgrade | `:1155-1162` (`rigs[type] = fresh` `:1160`; `scene.remove(old root)` `:1159`) | Whole-rig replacement: procedural rig discarded, `makeGlbRig(type)` rig (`:1003-1125`) installed. New rider Group (`:1115-1116`) ⇒ fresh cache entry. Only path that can resurrect a rider-less GLB rig (template-missing case, §1d). |
| R3 | Rig construction (creation, not mutation) | procedural `makeRig :775-862` (return `:861`); GLB `makeGlbRig :1113-1124` | First identity for a rig. `cloneSkinnedScene` skeleton remap (`:965-976`, new `Skeleton` `:972-973`) runs here, **before** the rider is exposed — the seam's array-identity check (posehashseam §4.2.2) can never see a post-cache remap today. |

### 1b. In-place — rider/world transform (identity + skeleton unchanged)

| # | Site | Lines | Effect on cache |
|---|---|---|---|
| I1 | `update()` skate rider lean/crouch | `:6632-6637` | `rig.rider.scale.y` + `rotation.x/z` lerped per play frame. Bone `matrixWorld` includes this ancestor transform ⇒ hash moves during play even with mixer frozen; topology cache unaffected. Seam forces `root.updateMatrixWorld(true)` per sample (posehashseam §4.3), so no stale matrices. |
| I2 | `update()` bike rider lean/steer | `:6644-6648` | `rotation.y/x/z` only. Same as I1. Car branch (`:6656-6673`) never touches `rig.rider` (procedural cars have none; GLB cars' riders are mixer-driven only). |
| I3 | Rider parent attach/detach | build `:989,:1120`; swap `:1199,:1201` | `riderClone` under `rHolder` (`:985-989`) under rider Group; parent is `deck` (skate) or `lean`/`vehicleParent`. No post-build reparenting except R1's whole-rider swap. Ancestor chain is read live via `matrixWorld`, never cached. |

### 1c. In-place — playback/action state (identity + skeleton unchanged; pose changes)

| # | Site | Lines | Effect on cache |
|---|---|---|---|
| P1 | `playClip(rig,name)` | `:1169-1179` (`next.reset()` `:1173`, fades `:1175-1177`, `currentAnim=name` `:1178`) | Cross-clip reset/fade on the **same** actions dict. Topology cache valid; any cached action ref / `currentAnim` snapshot would go stale. Seam's `rigState` reads live (§4.4 of posehashseam). |
| P2 | `tickPlayerAnimations(dt)` | `:1452-1513`: emote hold `:1458-1465`, Victory queue `:1467-1471`, bail hold `:1474-1479`, ollie trigger+scale `:1484-1488`, locomotion select `:1498-1510`, `BikePedal.setEffectiveTimeScale` `:1507`, `mixer.update(dt)` `:1463,:1471,:1478,:1512` | The only live bone-binding path for player rigs. Timers (`emoteT/bailT/ollieT/idleT`) live on the rig, survive R1 by design (`:1184`). Guard `:1454` (`!rig.mixer \|\| dt<=0` → return) is what makes procedural rigs mixer-less-safe. |
| P3 | `startEmote(name)` / `cancelEmote()` | `:1433-1445` (guards `:1435-1436`, `playClip` `:1437`, `emoteT` `:1439`; cancel `:1444`) | Emote = P1 + timer. Same rider, same skeleton; mid-fade bones are a blend of two actions on one skeleton — hash changes, layout must not. |
| P4 | `bail()` | `:5477-5499` (emote cancel `:5494`, `playClip('Bail')`+`bailT=1.2` `:5495-5497`; skate-only, clip-guarded) | Same as P3. Callers: `:1898,:5528,:6359,:6428,:6442` — all funnel through `bail()`, no second Bail-entry path. |
| P5 | Swap clip-restore (on the *new* actions) | `:1206-1210` (`action.time=prevTime`, `if (prevTS) action.timeScale=prevTS`) | Writes land on the new dict after P1 untouched-by-fade. Known wart: `prevTS=0` dropped (`:1210`) — a playback bug (mixerleaks L2), **not** a cache issue; topology rebuild at R1 is unaffected. |

### 1d. `setVeh` + boundaries — target switch, zero rider mutation

| # | Site | Lines | Effect |
|---|---|---|---|
| V1 | `setVeh(type)` | `:3987-4022`; all-rigs loop `:4011-4015` (`emoteT=0`, `pendingVictory=false`, `root.visible = key===type`, board rotation reset) | **Does not touch `rig.rider`, `rig.mixer`, or `rig.actions` on any rig.** Only switches which rig is visible/current (`player.vehType/type` `:3990-3991`). Callers: keys `:4035-4044`, buttons `:4093`, `startRun` (via `:5918` area), `initPlayerVehicles :1165`, restart `:7106`, survival guard `:5986`. Cache impact: none for explicit-type `poseHash(type)`; fatal only if the seam caches a default/current target (§3-S2). Inactive rigs keep their last-bound pose — sampling one is legal but stale-by-design (tickgate U6). |
| V2 | `startRun` all-rigs loop | `:5894` (`emoteT=0`, `pendingVictory=false`) + `setVeh` inside | Same class as V1. Proposed `resetPlayback` sites (resetplay §2.2: `setVeh :4011` loop, `startRun :5894` loop, new `quitToTitle` loop) would add in-place `paused=false; timeScale=1` per action — identity/topology unchanged, pose diverges on next `mixer.update` (§3-S6). |
| V3 | Proposed `resetPlayback(rig)` (unlanded) | resetplay §2.1 snippet; mixerleaks M2 | Iterates `rig.actions` **read live at call time** — after R1 that is the new dict, correct by construction. Explicit non-site at `swapRiderVariant` (resetplay §2.2: swap must *preserve* the hold). No interaction with a rider-keyed topology cache provided the cache never captures `actions`/`mixer` refs. |

### 1e. Procedural / mixer-less rigs — the null-rider trap

| # | Site | Lines | Effect |
|---|---|---|---|
| F1 | `makeRig` procedural | skate rider `:805-809`, bike rider `:819-823`, **cars: `rider` stays `null`** (`:784`, else-branch `:837-857` never assigns); return `:861` has **no `mixer`/`actions`/`currentAnim` fields** | Skate/bike: non-null Group with no skeleton (traverse finds no `isSkinnedMesh`). Cars: `null` rider — WeakMap key would throw. All: seam must short-circuit to `no-skeleton-rig`. |
| F2 | Variant procedural fill | `:924-926` (`rigs[t] = makeRig(rigCat(t))` for police/taxi/farm/trail/longboard/ebike/atv) | Same as F1; replaced wholesale by R2 when GLBs load. |
| F3 | `makeGlbRig` template-missing | `:1111-1121` (`mixer=null, actions={}, rider=null` when no `riderTpl`) | GLB rig *without* rider. `swapRiderVariant` skips it forever (`:1193` `!rig.rider`) — R1 cannot resurrect it; only R2 (re-`makeGlbRig` with template present) can. Seam: `no-skeleton-rig`. |
| F4 | Guards that already assume no-mixer | tick `:1454`, emote `:1435`, bail `:5495`, swap `:1193` | Pattern to mirror in the seam: check `rig && rig.mixer && rig.rider` before touching skeleton (posehashseam §4.2.1 does). |

### 1f. Out of scope (never `rig.rider`)

Pedestrians: separate clones/mixers (`ped.mixer.update :2057`, build/entry elsewhere),
never in `rigs`, never swapped. Pose-hash v1 is rider-only; `resetPlayback` scope is
`rigs[*].actions` only (resetplay §2.4, pedguard S-P1 — resetting ped `timeScale`
would corrupt gait). No other `.rider =` assignment exists in `web/game.js`
(grep: only `:1202`); no other `rigs[...] =` (only `:925` fill and `:1160` R2).

## 2. Staleness scenarios

| # | Scenario | Mechanism | Verdict |
|---|---|---|---|
| S1 | Variant swap → `poseHash(sameType)` | R1 mints new Group ⇒ WeakMap miss ⇒ traverse+layout rebuild. Old entry GC'd with old rider (value→bone refs are ephemeron-safe; runner refs are the only leak risk). | **Safe by construction** — the headline case. Fails only under type-keying (forbidden). |
| S2 | `setVeh('bike')` → `poseHash()` (no arg) | V1 changes `player.vehType` only. A seam that cached the first-resolved rider returns the *previous* rig's frozen bones while the player drives the new rig — false-green freeze proof on an invisible, unticked rig. | **Unsafe if default-target is cached; safe if resolved per call** (Guard 1). Proofs should pass explicit types. |
| S3 | Emote/Bail cross-clip at frozen `dt` | P3/P4 → P1 on same skeleton; mid-fade weight pair blends two clips. Hash must change, layout must not. | **Safe for topology cache**; stale only if hash/action state were cached (Guard 2 prohibits). |
| S4 | Swap-while-paused, sample before bind | R1 while paused: new rider at bind pose until first `mixer.update` (tickgate S3 `update(0)` when landed). `poseHash` pure-read returns bind-pose hash for sample 1. | **Not cache staleness** — topology rebuilds correctly; the *value* is pre-bind (posehashseam R6: one bind allowed before baseline). Runner protocol issue, not seam issue. |
| S5 | Boot: sample procedural rig, then GLB loads | F1/F2 → R2. If the seam negative-cached `no-skeleton` **by type**, the GLB rig would never hash. Keyed by rider: procedural skate/bike entry is a valid miss-next-time (new Group); procedural **car** rider is `null` (F1) and GLB-missing rider `null` (F3) — WeakMap access itself throws. | **Safe iff** null-guard precedes WeakMap (Guard 3) and no type-keyed negative cache. |
| S6 | `resetPlayback` lands → `setVeh` while paused | V2/V3: all rigs' actions unpaused + `timeScale=1` in place. Next tick's `mixer.update(dt)` advances `time` → next hash differs from pre-boundary hash. | **Real pose change, not staleness.** Topology cache unaffected (same rider/skeleton). Proof rows must assert `rigState` (paused/TS), not hash equality, across the boundary; and resetPlayback must **not** be called from R1 (resetplay §2.2) or S4's preserved hold is destroyed. |
| S7 | `setVeh` away-and-back while paused | Inactive rig not ticked (tick addresses current rig only, `:1453`), keeps last bind incl. stale mid-fade blend. | Hash(back) == hash(before) expected for the *inactive* rig — correct, but proofs must not read it as "live pose" (Guard 1 + explicit types). |
| S8 | In-place bone-array mutation under same rider | No live path: remap (`:972`) is build-time only (R3). Hypothetical future in-place `skeleton.bones[i]=…` keeps array identity ⇒ posehashseam §4.2.2 check passes while layout digest (captured once) goes stale. If bones were stored **by reference** and iterated live, pose would still read new bones; only `layout` would lie. | **Residual/future risk only.** Recorded; no fix needed at PH-S1. Same class: first-`isSkinnedMesh` assumption (posehashseam §4.2.3) breaks if a variant template ever ships a second skeleton — census (`otherDiff`) is the tripwire. |

## 3. Top risks

| # | Risk | Sev | Mitigation |
|---|---|---|---|
| K1 | Implementer keys cache by type/current-rig (the obvious shortcut) — S1/S2/S5 all fire | **High** | Guard 1+4 in PH-S1 diff comment + proof rows below asserting identity change on swap. |
| K2 | Cache value grows beyond topology (hash, elements, actions, mixer) during PH-S1→S2 edits — S3/S6 fire silently | High | Guard 2; grep proof: `_poseCache` value fields limited to `{skeleton,bones,layout,skinned,otherDiff}`. |
| K3 | `null` rider (procedural cars F1, GLB-missing F3) reaches WeakMap → throw in probe, or type-keyed negative cache → vacuous green (S5) | Med | Guard 3; PH-S1 smoke must call `poseHash` on a procedural car rig. |
| K4 | `resetPlayback` (M2) lands without R1 exclusion or before PH-S2 rows exist — swap-while-paused preservation (P5) masked as cache failure | Med | Landing order: PH-S1 → PH-S2 manual rows (§4-M) → tickgate/resetplay; diffs stay separate commits (posehashseam §6). |
| K5 | Inactive-rig sampling read as live pose (S7) in gate-lane proofs | Med | Explicit-type sampling + `rigState.glb/currentAnim` asserted per row. |
| K6 | Multi-skeleton variant template ships → first-mesh cache misses bones (S8 tail) | Low | Census row in PH-S2 (`skinned`/`otherDiff` non-empty ⇒ v1 blind spot declared, per posehashseam R4). |

## 4. Slices

| Size | Slice | Content / gate |
|---|---|---|
| **S** | PH-S1 seam, hardened | posehashseam §4 block after `tickPlayerAnimations :1513` **plus Guards 1–4 as stated contract**: per-call target resolve, topology-only WeakMap value, `!rig.rider` guard before WeakMap, layout recomputed on miss. Own commit, revertible alone. Gate: §5 static + smoke rows. |
| **M** | PH-S2 manual-lane runner rows for this audit | New rows beside posehashseam PH-S2: (a) swap each variant while paused → layout may change, bones identity must change (assert via returned `bones` count + a probe-exposed entry counter or skeleton ref compare), hash Tier-B vs restored-time reference; (b) `setVeh` cycle with explicit-type samples — inactive rig hash unchanged, active rig follows tick; (c) emote + bail entries — layout identical, hash changes; (d) procedural car + GLB-missing rig → `no-skeleton-rig`, no throw, exit≠pass. |
| **M** | `resetPlayback` landing guard (with resetplay M2) | Helper per resetplay §2.1 (live `rig.actions` iteration, rigs-only); call sites setVeh/startRun/quitToTitle only — **never** `swapRiderVariant`, never `resumeGame`. Gate: rigState paused/TS asserts across boundary (§5.6), PH-S2 rows (a)–(c) re-run green. |
| **L** | Tickgate S3 interplay | `update(0)` bind in tick (posehashseam PH-S3 gate lane): rows for swap-while-paused bind-before-baseline (S4), mid-crossfade δ (S3), phone 390×844. Only after S+M green; pre-S3 red baseline recorded first. |
| **L** | Future-proofing (only if triggered) | In-place remap or multi-skeleton templates (S8): layout digest validated per sample (cheap name-hash compare) or full skinned census in v1 hash. Trigger: census `otherDiff` non-empty or any post-build `skeleton.bones` write appearing in grep. |

## 5. Proof bar

1. **Static (PH-S1):** grep `\.rider\s*=` in `web/game.js` returns only `:1202`
   (+ seam's read-only uses); grep `poseHash|rigState` confined to seam block +
   two `__rsw` assignments; no `mixer.update` inside seam (pure-read rule).
2. **Smoke:** `poseHash()` on procedural skate (non-null rider, no skeleton) and
   procedural car (`rider=null`) both return `{error:'no-skeleton-rig'}`, zero
   console errors; `rigState()` returns live shape on both rig classes.
3. **Replacement (S1/M-a):** for ≥2 GLB rig types × each variant A–E: sample →
   `swapRiderVariant` → sample. Bones-array identity must differ (cache miss
   observable), layout stable-or-changed per actual template bones, Tier-B hash
   equality at restored clip time only.
4. **Target switch (S2/S7/M-b):** paused freeze on bike → `setVeh('car')` →
   explicit `poseHash('bike')` unchanged, `poseHash('car')` independent;
   `poseHash()` default equals the explicit current-type sample every call
   (resolve-per-call proof). Two consecutive runner runs identical.
5. **In-place playback (S3/M-c):** `startEmote('EmoteWave')` and skate `bail()`
   from identical frozen states: layout identical before/after, hash changes,
   `rigState.currentAnim` reflects new clip — proving topology cache did not
   freeze action state.
6. **resetPlayback (M, when landed):** seek-hold state → boundary call →
   `rigState` shows `paused=false, timeScale=1` on all actions; hash equality
   asserted only after a bind tick, never across the boundary itself (S6);
   swap-while-paused row re-run confirms preserved `paused/timeScale/time`
   on the *new* actions (resetplay §2.3 S2 order), proving M2 did not leak
   into R1.
7. **Vacuous-green guard:** rows 3–5 with no GLB rig loaded ⇒ lane-invalid
   (exit 2), never pass (posehashseam R5/P6).

Skipped/not checked: no browser run (CLOUD/LIGHT) — all rows above are the
landing-time bar, not executed results; ped skeletons excluded by design;
GLB template bone-count parity across variants A–E (census is an M-slice row,
not verified here); `three.module.js` internals beyond the cited r169 traces in
prior lane docs.

End: skipped — browser execution, any code application. Risk to know: this
audit validates the *designs* against live paths at `33ca7a0`; if PH-S1 lands
with Guards 1–4 dropped in review, S1/S2/S5 become live false-green hazards
rather than hypotheticals — paper/verdict diverged. Re-grep the §1 sites at
apply time (batch drift has moved anchors before, posehashseam R7).
