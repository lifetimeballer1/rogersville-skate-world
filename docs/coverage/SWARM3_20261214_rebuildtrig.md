# SWARM3 2026-12-14 — `rebuildBaseColliders` trigger + cost audit

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified
`git rev-parse --short HEAD` = `93fc92e`, boss batch1; grep-verified this
pass). `web/game.js` + `web/base.js` targeted, read-only (cloud/light lane:
no code edits, no browser). Inputs: `SWARM3_20261214_enclosure.md` §2.6
(choke point, signature), `SWARM3_20261214_spatialindex.md` §3.4
(`collVersion`), `SWARM3_20261214_thermal.md` (per-frame ghost validation).
**Snippets are design only — NOT applied.**

## Verdict: **SAFE TODAY — event-only choke point, no guard shipped; cost trivial except gate-geometry churn**

`rebuildBaseColliders()` (`game.js:4520-4556`) is the single choke point for
the base collider tail: every in-game mutation wrapper (place/remove/
rotate/gate/repair/raid/site-switch/boot/exit) calls it synchronously in the
same stack as the mutation, it is idempotent (strip-by-identity, §2), and it
never runs per frame (14 call sites, all event-driven — §1). There is **no
signature guard and no `collVersion` in shipped code** (grep: `collVersion`
0 hits in `web/game.js`): every call pays a full O(B+P+G) rebuild (§3), which
is negligible at event frequency. The genuine risks are all *future/bypass*
shaped: direct `base.*` calls via the exposed `window.__rsw.base`
(`:5232`), exception-after-mutation inside `base.js`, wholesale
`town.buildings` replacement dropping the tail, and a naively-keyed signature
guard (§4). Adding enclosure/collVersion hooks at this choke point is safe
**only** if the signature includes the array epoch (§5-M).

## Glossary (6)

| Term | Meaning |
|---|---|
| Base tail | The ≤64 piece footprints appended to `town.buildings`/`town.buildingBB` by `rebuildBaseColliders` (`game.js:4543-4545`), minus walk-through (`:4474`), rubble (`hp≤0`, `:4538`) and open gates (`:4539`) |
| Choke point | `rebuildBaseColliders` + its trailing `rebuildGateVisuals()` (`:4555`): the one place colliders, gate prune (`:4547-4553`) and visuals refresh together |
| Strip-by-identity | Rebuild starts by removing exactly the pts arrays held in `baseTailPolys` (a `Set`, `:4522-4530`) from `town.buildings` — makes repeat calls idempotent and wholesale-replacement-proof |
| Signature guard | *Proposed* (enclosure §2.6): skip recompute when `site.id + serialize() + gateOpenBySite[site.id]` is unchanged. **Not shipped for colliders** |
| CollVersion | *Proposed* (spatialindex §3.4): counter bumped at the 3 `town.buildings` replacement sites so a lazily-built spatial index knows to rebuild. **Not shipped** |
| Ghost validation | `base.update()` → `refreshGhost()` (`base.js:643-646,557-577`): per-frame placement re-validation of the *ghost* only; mutates no pieces, needs no collider rebuild |

## 1. Trigger inventory (every call site, HEAD `93fc92e`)

16 lines mention the symbol: 1 definition, **14 call sites**, 1 probe
exposure. All 14 are synchronous in the mutating wrapper — no frame can
render/pushOut between mutation and rebuild except the noted exceptions.

| # | Trigger | Call site | Mutex / guard |
|---|---|---|---|
| 1 | Place (tap/palette/probe) | `game.js:4403` in `basePlaceAt :4396-4418` | Only `r.ok` from `base.tryPlaceAt` (`base.js:501`, push `:493`); unaffordable return `:4398` pre-mutation |
| 2 | Remove selected/at | `game.js:4432` in `baseRefundRemoved :4430-4449` | Only `r.ok`; wraps `removeSelected/removeAt` (`base.js:518-532`) |
| 3 | Gate toggle via `setGateOpen` | `game.js:4620` | Unconditional after state write; callers: palette Gate btn `:5095`→`toggleSelectedGate :4625`, double-tap `:4141`→`toggleGateAt :4630`, probes `:5260-5261` |
| 4 | Rotate selected piece | `game.js:4639` in `baseRotateSelected :4636-4641` | Only `r.ok`. **No in-game UI caller** (palette Rotate `:5093` rotates the *ghost*); probe-only `:5237`. `base.rotateAt` (`base.js:551`) has no wrapper |
| 5 | Repair — save-fail revert | `game.js:4672` | `base.load(snapshot)` then rebuild; intermediate mutated load (`:4668`) never rebuilt/rendered |
| 6 | Repair — success | `game.js:4684` | After `load(data)` hp=max (`:4667-4668`) + save-verify (`:4670`); charge after (`:4679`) |
| 7 | Raid damage — load-fail revert | `game.js:4788` in `applyBaseDamage :4760-4811` | `load(snapshot)` + rebuild + palette |
| 8 | Raid damage — save-fail revert | `game.js:4797` | Same |
| 9 | Raid damage — success | `game.js:4804` | Batched: one rebuild per `applyBaseDamage` call regardless of hit count. Callers: `resolveRaidNight :4897` (nightfall `:6176,:6469`, death `:6114`), `applyDamage :4815` (per-hit contract) |
| 10 | Site switch — same-site restore | `game.js:4961` in `switchSite :4952-4966` | Rebuilds even when no archive exists (`r={ok:true}`, `:4959`) — wasted full rebuild |
| 11 | Site switch — other site | `game.js:4980` | `selectSite` (`base.js:661`, pieces=[]) → `load(payload)` → rebuild, one sync stack; load-failure still rebuilds (`:4982` toast after) |
| 12 | Build-mode exit (safety net) | `game.js:5167` in `exitBuildMode :5160-5169` | Always (after `archiveActiveSite :5166`) — second consecutive rebuild after the last in-build mutation |
| 13 | Boot load | `game.js:5282` in `initBase.ready.then :5267-5286` | `selectSite(bootSiteId)? :5279` → `load() :5281` → rebuild |
| 14 | Probe reset | `game.js:5266` `__rsw.baseReset` | `base.reset()` (`base.js:478-485`, pieces=[]) + rebuild |
| — | Probe direct call | `game.js:5259` `__rsw.rebuildBaseColliders = …` | Manual resync available to any console/probe caller |

**Non-triggers (correctly no rebuild):** ghost moves/rotation
(`base.rotateGhost :5093`, `setGhostWorld :4116,4123`), selection, palette
refresh, `base.update()` per frame (`:6925` → `base.js:643-646`), telegraphs
(`raidTelegraphTick :4917`), early returns before any mutation
(`applyBaseDamage :4769,4784`; repair unaffordable/undamaged `:4661-4663`).

## 2. The function + signature-guard behaviour (current)

```
rebuildBaseColliders()                                   game.js:4520-4556
  guard: if (!base || !base.isLoaded()) return;         :4521  (tail NOT stripped if !loaded)
  strip: if baseTailPolys.length:                       :4522-4530
           oldTail = Set(baseTailPolys); forEach town.buildings (B≈3,665):
           keep non-tail pts+BB into fresh arrays; town.buildings = kept
  rescan: baseTailPolys=[]; for p of base.listPieces():  :4531-4546
           skip walk-through/hp≤0/open-gate; fp=base.footprint(...base.js:345)
           push pts corners + BB; baseTailPolys.push(pts)
  prune:  delete gateOpenBySite[site] keys not in liveGateKeys (:4547-4553)
          (+ saveGateState() only if pruned)
  count:  window.__rsw.baseColliders = baseTailPolys.length        :4554
  visuals: rebuildGateVisuals()                                    :4555
```

- **No signature/memo guard exists.** Successive calls with identical state
  (exit-build after place, same-site switch with no archive) pay the full
  rebuild again. Idempotence is by construction (strip-by-identity), so
  duplicates can never accumulate — the safety property a guard must not
  break.
- **`lastGhostSig`** (`base.js:557-575`) is ghost-message dedup only; it does
  **not** skip the per-frame `validate()` work (§3).
- **Proposed guards (not shipped):** enclosure signature
  (`site+serialize+gateMap`, enclosure §2.6) and `collVersion` bumps at the
  3 replacement sites (spatialindex §3.4: after `buildWorld :3384`, after
  `mergeBlenderCollision :2325`, at end of rebuild `:4554` — grep confirms
  these are the *only* `town.buildings =/push` sites in `game.js`).
  Enclosure hook belongs **after gate-prune (`:4553`), at `:4554`** so it
  sees pruned gate state (enclshadow note).

## 3. Cost arithmetic per rebuild (`seen` in code; ms = UNMEASURED)

Let **B≈3,665** static colliders (spatialindex §1: 1,226 kept OSM + 2,439
Blender rects, pre-ghost-drop ±7, +tail), **P ≤ 64 pieces**
(`BASE_MAX_PIECES`, `base.js:18`; enforced at place `:382`, load `:469`),
**T ≤ P** old tail, **G ≤ P** intact gates. Sites are 12×16 m, 4-point
polygons (`base_sites.json`), so `cellCentre`'s reduce is O(4).

| Step | Work | Count at max (P=64) |
|---|---|---|
| Strip (`:4522-4530`) | `Set(T)` + scan B w/ `Set.has` + 2 fresh arrays of B−T refs | ≈3,665 iterations + 7,300 pushes — **dominant term** |
| Piece loop (`:4535-4546`) | `listPieces()` copies P objects (`base.js:673`); `footprint()` (`base.js:345-358`: reduce O(4) + 4 corner arrays) per non-skipped piece; pts+BB alloc per accepted piece | ≤64 copies, ≤64 footprints, ≤64×2 arrays |
| Gate prune (`:4547-4553`) | `Object.keys` over site gate map ≤ P; `saveGateState` JSON **only if pruned** | ≤64 keys |
| Visuals (`rebuildGateVisuals :4577-4611`) | **2nd** `listPieces()` copy; per intact gate: `footprint` again + `sampleGroundGrid` + `new BoxGeometry` + `Mesh`; old geometries disposed (`:4570-4576`) | ≤64 geometries alloc+dispose+GPU re-upload — **heavier than the collider tail itself when G is large** |
| **Total** | **O(B + P + G)**, event-only | ≈3.7k simple ops + ≤64 footprint/geometry pairs |

Frequency: 1 rebuild per place/remove/rotate/gate/repair action, 1 per
batched raid (`resolveRaidNight` → one `applyBaseDamage`), 1 per switch/
exit/boot. Worst realistic burst: rapid build-mode tapping (human rate,
≪10/s) or future per-hit raider actors calling `applyDamage` (`:4815`) —
each hit = 1 full rebuild; at ~10 hits/s that's ~37k scan-iterations/s, still
small, but the G-geometry churn is the part that scales badly (§4-R5).

Per-frame ghost validation for contrast (`frame :6925` → `base.update :643`
→ `refreshGhost :557`): `validate()` = footprint + ≤64 piece footprints +
overlap tests + 5×`sampleGround` + 4 corner point-in-polygon, **every frame
while buildMode** (≈64×60 ≈ 3.8k footprint/overlaps/s at max pieces) — the
`lastGhostSig` compare (`:569-570`) suppresses only the toast. It mutates
nothing, so it correctly triggers no rebuild; copying its cadence for a
collider signature check would mean `serialize()` (≤64 fresh objects,
`base.js:412-418`) + JSON per frame — exactly the GC churn thermal §Risk 4
warns against. Signature checks belong at the event choke point and lazily
at the raid resolver (once/night), never in `update()`.

## 4. Top 5 stale-collider risks

1. **Raw module bypass (probe/future code).** `window.__rsw.base = base`
   (`:5232`) exposes `tryPlace/removeAt/rotateAt/load/reset/selectSite`
   directly; `base_test.html:167,171,172,222,247` already calls them raw.
   Any such call mutates `pieces` + meshes (`rebuildMeshes`, `base.js:283`)
   with **no** `rebuildBaseColliders` — colliders stale until the next
   wrapper event or build-exit (`:5167`). Today all `game.js` direct
   `base.*` mutations sit inside the §1 wrappers (intermediate
   `load/selectSite` states are same-stack and rebuilt after), so this is a
   latent trap, not a live bug.
2. **Wholesale replacement drops the tail.** `mergeBlenderCollision`
   (`:2320-2325`) and `buildWorld` (`:3384-3385`) replace `town.buildings`
   wholesale; `baseTailPolys` refs are orphaned and tail colliders silently
   vanish (walk-through walls) until the next rebuild — which then
   self-heals (identity strip finds nothing, re-appends). Boot ordering
   (`initBase :6979` → sync `mergeBlenderCollision :6981` → async
   `ready.then` rebuild `:5282`) keeps the window at title-screen-only
   today (spatialindex §3.4), but any future re-merge/rebuild post-placement
   strands colliders mid-play.
3. **Exception-after-mutation inside `base.js`.** `tryPlace` pushes then
   `rebuildMeshes()+save()` (`base.js:493-496`); `removeSelected` splices
   then rebuilds (`:522-525`); `rotateSelected` flips `rot` then rebuilds
   (`:545-547`). A throw in `rebuildMeshes` leaves the mutation live while
   the game.js wrapper (rebuild only on `r.ok`, no try/catch except place
   `:4401`) skips its rebuild — stale until next event. Low probability,
   no revert path.
4. **Naive signature guard (the proposed fix creating the bug).** Skipping
   rebuild on an unchanged `site+serialize+gateMap` signature is wrong when
   (a) `town.buildings` was wholesale-replaced under an identical signature
   (R2 becomes permanent, not transient) — signature **must** include the
   array epoch/`collVersion`; (b) the signature omits `hp` — `serialize()`
   includes it (`base.js:416`), so a type/cell/rot-only key would miss
   rubble transitions (`hp≤0` skip `:4538`); (c) prune+visuals side-effects
   (`:4547-4555`) get skipped too — gate panels stale even if colliders
   coincidentally match. Gate orphans also survive: rotated gates lose
   their key and default closed (`:4480,4547-4553`) — consistent today,
   surprising if a guard freezes the prune.
5. **Per-hit raid actors + gate-geometry churn.** `applyDamage :4815`
   rebuilds per call; future raider actors hitting per-frame would repay
   O(B) + ≤G `BoxGeometry` alloc/dispose (`:4594,4603`) per hit, and
   `rebuildGateVisuals` rebuilds *all* gate meshes on *every* rebuild even
   when no gate changed. Not stale, but the cost cliff if density/hit-rate
   grows (P cap 64 bounds it).

Silver lining worth pinning: every failure path that *does* load a snapshot
(repair `:4671-4672`, raid `:4787-4788,4796-4797`, switch load-fail `:4980`)
rebuilds after the revert, and pre-mutation early returns correctly skip —
the revert symmetry is complete at HEAD.

## 5. Slices (design only, nothing applied)

### S — counters + audit assertion (½ day)

`window.__rsw.colliderAudit()` beside `:4554`: returns
`{buildings: town.buildings.length, tail: baseTailPolys.length,
expected: staticCount + tail}` where expected-tail is recomputed from
`listPieces()` filters (`:4537-4539`); assert equal after every §1 trigger
in a probe sequence. Counters: `rebuilds`, `rebuildsThisFrame`
(reset in `frame :6913`), last-rebuild ms (`performance.now()` bracket).
No behaviour change; proves R1/R2 windows empirically.

### M — guard done right + collVersion (with spatialindex/enclosure)

Bump `collVersion` at the 3 replacement sites (spatialindex §3.4 exact
lines); cache `lastBuiltSig = collVersion + '|' + site.id + '|' +
JSON.stringify(base.serialize()) + '|' + JSON.stringify(gateOpenBySite[site.id] || {})`
at `:4554`; skip *only* the strip+rescan when sig matches (still run prune
cheaply? No — prune is inside the sig's gate map; document that pruned-key
persistence needs the sig to include the prune result, or run prune
unconditionally and fold its outcome into the sig). Hook enclosure
recompute after prune at `:4554` under the same sig. Rebuild gate visuals
only when the gate subset of the sig changed (cheap pre-filter:
gate keys+open flags). This kills the exit-build/double-tap wasted rebuilds
and gates the geometry churn, without R4(a)/(b).

### L — incremental tail + pooled gate visuals + batched damage

Track pts per piece index (`tailByIndex`) in `base.js`-adjacent shell
state: splice/push only changed pieces instead of scanning B; pool
`BoxGeometry` per (type,rot) gate dims (dispose never, reuse); coalesce
`applyDamage` calls via a dirty flag flushed once before `update()` physics
in `frame()` (O(1) boolean check per frame — thermal-safe). Only worth it
if raider actors land; P≤64 cap means S+M already buy 95% of the win.

## 6. Proof bar

1. **Trigger fixture (binding):** drive all §1 triggers via
   `window.__rsw` (place, remove-selected/at, rotate-selected, gate
   open/close both buttons + double-tap, repair success + forced save-fail,
   raid non-kill + kill-to-rubble + both revert paths, same-site +
   other-site switch incl. load-fail, exit-build, `baseReset`, boot load).
   After each: `town.buildings.length === staticB + expectedTail`,
   no duplicate pts (`new Set(tail).size === tail.length`), tail pts equal
   `base.footprint(type,cell,rot).corners` for exactly the
   hp>0 ∧ ¬walkthrough ∧ ¬open-gate set, `__rsw.baseColliders` matches,
   closed-gate visual count == intact closed gates. Zero mismatches.
2. **Bypass detection:** raw `__rsw.base.removeAt` (R1) and a forced
   `mergeBlenderCollision` re-run (R2) must be *detected* by S's audit
   (length mismatch reported) — pinning the known-stale windows until M.
3. **Cost (measure, don't assume):** 200 rebuilds at P=64/G=64 (worst
   legal layout): report median/p95 ms desktop + phone; assert
   rebuilds/frame == 0 over a 60 s build-mode soak with ghost moving
   (per-frame ghost validation must not trigger rebuilds); phone numbers
   are supporting evidence only until a 10-min soak per thermal §Proof.

---
Skipped: browser/device run and any code change (cloud/light lane). B≈3,665
is spatialindex's static count over shipped data — runtime B must be printed
by the S probe; §3 recomputed if it differs >10%. Risk the owner must know:
the proposed signature guard (enclosure §2.6) is safe for *enclosure*
derivation but must **not** skip the collider strip/rescan unless keyed on
the array epoch — see R4.
