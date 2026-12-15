# SWARM3 — RIG MONOTONIC BUILD-ID SPEC (2026-12-14, HEAD `33ca7a0`)

Scope: junction `rogersville-world/` only, HEAD verified `33ca7a0`
(`git rev-parse --short` + log this pass). CLOUD/LIGHT: **no browser, no code
edits** — diff snippets below are proposals, **NOT applied**. Lane: the new
aspect inside weakguard WG-4 (`SWARM3_20261214_weakguard.md` §3.4): swap
self-invalidation asserted via a monotonic build id, because layout may
legitimately stay identical across rider variants. Inputs:
`SWARM3_20261214_rigcache.md` (R1 `:1202` atomic replace),
`SWARM3_20261214_posehashseam.md` §4.2/§4.3 (seam, unlanded),
`SWARM3_20261214_weakguard.md` WG-1…WG-4 (unlanded). Grep at HEAD over
`web/game.js`: `poseHash|rigState|WeakMap|_topoBuildSeq|buildId` = **0 hits** —
no seam and no build id exist yet; nothing here patches a live bug.

## Verdict: GO as a PH-S1 amendment — supersede WG-4's mint point only

Keep WG-1 (null-guard before WeakMap), WG-2 (topology-only entry), WG-3
(per-call target) unchanged. Replace exactly one WG-4 detail: weakguard mints
`build` as `++_topoBuildSeq` **at WeakMap miss** (weakguard §3.1 line
`build: ++_topoBuildSeq`, §3.2). This spec mints at **rig creation** instead:
a rig-level `buildId` stamped by three increment points (§2), copied into the
topology entry at traverse-build (`entry.build = rig.buildId`, seam never
mints). Why the mint point matters, beyond elegance:

1. **Observable without sampling.** Weakguard's `build` exists only after a
   first `poseHash` on that rider. A runner can then miss the entire class:
   sample → swap → sample-after-restored-time where `hash` and `layout` both
   legitimately match pre-swap values (same clip/time replayed, §2 A3) reads
   as "nothing changed" while the entry under test is the *new* rider's.
   `rigState().buildId` answers live, before any traverse.
2. **Procedural rigs get an id.** `rider=null` rigs (audit A1 cars, A2
   template-missing) never build an entry, so weakguard's counter is
   undefined for exactly the rigs PH-S2 must prove lane-invalid rather than
   silently skipped. A rig stamp exists on every rig object from birth.
3. **Cross-rig order.** One global seq makes "created after" decidable
   between two rig objects (boot-procedural → GLB upgrade, A4) with no
   sampling in between. Weakguard's seq orders *entries*, not rigs.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Build seq | One module-level counter, `let _rigBuildSeq = 0`, `++` only at the three mint points (§2). Never reset/decremented in-page; first stamp is 1, so `0`/absent = unstamped. |
| Build id | `rig.buildId` — immutable stamp copied from the seq at the moment that rig object (or its rider) was created. Identifies a *build instance*, never a variant letter: A→B→A mints three distinct ids. |
| Topology entry | WeakMap value keyed by rider Group: `{build, skeleton, bones, layout}` (+ WG-2's optional `skinned`/`otherDiff` census). `build` is copied from `rig.buildId`, never minted by the seam. |
| Layout digest | FNV-1a over bone names in skeleton order (posehashseam §4.3 `_poseLayout`). A *may-change* field across variants — evidence about topology, never about identity. |
| Rider identity | The `THREE.Group` in `rig.rider`, the WeakMap key. `null` on procedural cars + template-missing GLB rigs (WG-1 sentinel path). |
| Same-layout variant | A variant template whose bone names/order match another's, so `layout` is identical across a swap. The false-green/false-red trap class §3 guards against; whether A–E actually share layouts is a PH-S2 census question (not run here). |

## 1. Rig-creation audit (`web/game.js`, HEAD `33ca7a0`, re-grepped this pass)

Complete inventory (grep this pass): `.rider =` only `:1202`; `rigs[…] =`
installs funnel through `makeRig` (`:865-869`, `:925`) or `makeGlbRig`
(`rigs[type] = fresh` `:1160`); `++_rigBuildSeq`/`buildId` = 0 hits.

| # | Site | Lines | Identity fact the stamp relies on |
|---|---|---|---|
| A1 | Procedural `makeRig(type)` | fn `:775`, `let rider = null` `:784`, skate rider `:805-809`, bike rider `:819-823`, car else-branch `:837-857` (never assigns rider), return literal `:861` | Every procedural rig is born here — boot five `:864-870` (`skate/bike/car/pickup/suv`) and variant-category fallbacks `:925` (`rigs[t] = makeRig(rigCat(t))` for the other `PLAYER_VEH_FILES` keys `:878-891`). Cars: `rider=null`, no `mixer/actions/currentAnim` fields. Skate/bike: non-null Kit Group, no skinned mesh. Stamp in the return literal covers all 12 types, including null-rider ones. |
| A2 | `makeGlbRig(type)` | fn `:1003`, `let rider = null` `:1013`, `mixer=null` `:1111`, `riderTpl` ladder `:1113`, assign-only-if `:1114-1121`, return literal `:1123-1124` (`glb:true`) | Sole constructor of GLB rigs; called only from A4's upgrade loop `:1158`. Template-missing rigs still reach the return literal ⇒ still stamped; stamp there, not inside the `if (riderTpl)` block. A throw before the literal (caught `:1161`, procedural kept) never stamps — correct: no new identity was installed. |
| A3 | `swapRiderVariant(variant)` | fn `:1188`, early return `:1189`, loop `:1191`, skip `!rig.glb \|\| !rig.rider` `:1193`, teardown `:1198-1199`, `buildGlbRider` `:1200`, **atomic replace `rig.rider/mixer/actions` `:1202-1204`**, restore `:1206-1210` | The only `.rider =` in the file. Synchronous, no `await` in the loop ⇒ attempt+stamp cannot be observed torn. Skipped rigs (procedural, template-missing) are untouched ⇒ must not stamp. Stamp goes in the `:1202-1204` block, **not** inside `if (prevAnim …)` `:1206`. |
| A4 | `initPlayerVehicles` upgrade | `fresh = makeGlbRig(type)` `:1158`, `scene.remove(rigs[type].root)` `:1159`, `rigs[type] = fresh` `:1160`, catch keeps procedural `:1161` | Whole-rig replacement. **No stamp at `:1160`** — `fresh` arrives stamped from A2; stamping again double-counts. Only path that resurrects a rider-less GLB rig (A2). |
| A5 | `buildGlbRider(type, tpl)` | Group `:982`, clone `:988` (via `cloneSkinnedScene` `:965-976`, `new THREE.Skeleton` `:972`), mixer `:993`, actions `:994-999`, return `{rider, mixer, actions, riderClone}` `:1000` | Shared builder for A2 (`:1115`) and A3 (`:1200`); both callers drop `riderClone`. **Non-site:** stamping here *and* at A2/A3 double-mints per build (monotonic survives, exactly-count asserts die). Mint only where the id lands on the rig, per §2. |
| A6 | Pedestrians | `initPedestrians` `:1997`, `cloneSkinnedScene` `:2009`, templates B/C `:1140` | Separate clones/mixers, never in `rigs`. **Out of scope:** no stamp, no entry, no asserts. B/C feeding peds does not make ped clones evidence about player rigs. |

Tie-break rule the audit proves: every path that installs a new rider Group
into a rig passes through exactly one of A1-return, A2-return, A3-replace.
There is no fourth install path at HEAD to stamp.

## 2. Spec (diff-ready, NOT applied)

Placement: (i) counter declaration immediately before `makeRig` (`:775`,
after the preceding helper closes `:773`); (ii) A1/A2 stamps in their return
literals; (iii) A3 stamp in the `:1202-1204` block. The seam block itself
lands where weakguard/posehashseam put it — after `tickPlayerAnimations`
(fu
...[truncated 8545 chars]