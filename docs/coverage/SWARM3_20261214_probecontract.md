# SWARM3 (2026-12-14) — `__rsw` snapshot contract: implementation spec

**Scope:** design only, **no code applied** (diff snippets below are illustrative).
HEAD `33ca7a0` (git-verified). Builds on `docs/coverage/SWARM3_20261214_copyprobes.md`
(same inventory; this lane adds the tier assignment, copy helper, verb list,
migration order). No browser run.

## Verdict

**Adopt the 3-tier contract, migrate additively.** Today `__rsw` mixes live
aliases, copy-returning functions, one-way mirrors and two-way bridges with no
per-probe intent marker, so a harness can silently graduate from observing a
proof to manufacturing it (or read back its own inert write as evidence).
The fix is **not** "freeze everything": `%TEMP%\opencode\` harnesses
(`qasuite_run.py`, `batch2proof_run.py`, `qasuiteBH_run*.py` — measured
`__rsw.` hits: `state` 99, `survival` 66, `player` 37, `base` 36, `inventory`
13, `instancing` 11) legitimately *drive* through live handles. Contract:

- **OBSERVE** = copy + frozen snapshot, fresh per call. Writes to the result
  cannot reach the game; in strict mode they throw.
- **DRIVE** = named narrow verbs only. Whole-object handles are never the
  drive channel. Every proof through a verb is **mechanism-forced**, labelled.
- **LIVE** = retained only where identity is the point (renderer/scene/camera,
  `input`, DOM nodes, `base` API). Rule: **re-read through `__rsw` at every
  assertion, never hold a reference across frames/events, never assign
  `__rsw.<name> =`** (severs nothing — local bindings are unaffected).

Migration is additive-first (new snapshot/verb surface alongside live handles,
deprecate later) so running `%TEMP%` harnesses keep working unchanged until
they opt in. The two known mixed-contract flips get fixed in slice 1 because
they are *bugs in the probe itself*, not harness habits:
`instancing` (`game.js:2406` shallow-copy vs `:2411`/`:2414` live `instProbe`)
and `lastRaidReport` (`:5315` live in-memory vs sanitized copy post-reload).

## Glossary (6)

| Term | Meaning |
|---|---|
| **OBSERVE tier** | Copy-returning, frozen snapshot. The only tier allowed to *assert* game truth. |
| **DRIVE tier** | Named verb that mutates game state deliberately. Proofs through it are mechanism-forced, never emergent. |
| **LIVE tier** | Identity handle (Three/DOM/`input`/`base`). Re-read every assertion; never held, never reassigned. |
| **Bridge** | Writable primitive the game reads back (`survivalDay`, `forceRaidNight`). A drive input in disguise — must be documented at the assignment site. |
| **Write-inert mirror** | One-way primitive copy (`vehType`, `rigCat`…). Harness writes read back as fake evidence. Fix: getter-only. |
| **Mixed contract** | Same probe returns copy on one path, live object on another (`instancing`, `lastRaidReport`, `listSites` fallback). Contract flips with path/lifetime. |

## Exposure inventory + tier assignment (`web/game.js` unless noted)

### OBSERVE — copy/frozen snapshot (target state)

| Line | Probe | Today | Tier spec |
|---|---|---|---|
| :2451-2454 | `player, town, state, input, rigs` (+`ground()`) | L | `player`→`snapshot()` field-wise `{x,y,z,h,v,type,vehType,lift}` (+labelled teleport stays DRIVE, see below). `state`→snapshot `{mode,timed,time,score,combo,comboTimer,spots:[...state.spots],best,health,stamina,hunger,thirst}` (`state` def :107-113; `spots` is a `Set` JSON can't copy — spread it). `town`→counts only (`roads/buildings/buildingBB .length`, `spawn` scalars); never the arrays. `rigs`→names/lengths. `ground()` primitive return: already OBSERVE, keep. |
| :5423 | `state` (dup), `trick`, `trafficCars`, `grindSpots` | L | `state` duplicate deleted (one snapshot path). `trick`→snapshot `{air,airV,airTime,spin,charge,flip,shove,shoveTarget,popBonus,popKind}` (:2460). `trafficCars`→length + `{x,y,speed,cruise,edge,dir}` map copy. `grindSpots`→mapped `{x,y,dx,dy,len,h}` copies. |
| :1791 | `trafficGraph, trafficStats` | L / L* | `trafficStats`→already snapshot values; freeze at assignment (object + `speeds[]`). `trafficGraph`→`{nodes:n, edges:n}` counts; graph arrays never exposed. |
| :1924, :2041 | `pedestrians` | L | length + `{s,dir,speed}` map copies (path/mixer stay private). |
| :5424-5425 | `manual`, `grind` getters | G→L | Snapshot **values at read time**: `manualSnap()` → `manual ? {kind,pitch,vel,t} : null` (:2465), `grindSnap()` → shallow field copy or `null`. Immune to later `manual=null` swaps (:3997) — kills the stale-held-ref failure mode. Keep live getters only under LIVE (below) during migration. |
| :5291 | `inventory` | L | Wallet snapshot `{wood,stone,gold,…}` scalars via `snapshot()`; writes go through `grantResources` (DRIVE). |
| :7024 | `survival` `{hud,entrance,night,loot,objectives,cycle,banked,swarm}` | L | Snapshot scalars only: `{cycle,banked,lastObjective}` + counts (`swarm.enemies.length`). Never the sub-module objects — `survival.cycle=` is the known clock-jump (:7020). |
| :5335 | `gateState()` | C | OBSERVE exemplar — keep, route through shared `deepCopy` helper (§Copy helpers). |
| :5431 | `photoTour()` | C | Keep (`[...visited]` + JSON copy of `photoLife`). |
| :5428 | `chalDone()` | C | Keep (`[...chalDone]`, string elems ⇒ effectively deep). |
| :5318 / :5334 | `survivalStore()`, `siteArchives()` | C | Keep — copy-by-construction (fresh `loadSurvivalStore()`/`loadSiteArchives()` parse per call). |
| :5333 | `listSites()` | C/L mixed | `base.listSites()` copies (`base.js:660`); fallback `allBaseSites()`→`baseSitesList` (:5009) returns live array — copy the fallback. Single contract. |
| :2406/:2411/:2414 | `instancing` | C/L mixed | **Fix first:** all three paths assign `Object.assign({}, stats, instProbe, {appliedOpts:{...instProbe.appliedOpts}})` — shallow-fresh *and* copied nested opts. Freeze the result. |
| :5315 | `lastRaidReport()` | C/L mixed | Return a copy in-memory too: `structuredClone`-style copy of `lastRaidReport` before return (post-reload path already sanitized via store). Single contract either side of reload. |
| :3833 | `guardCensus` | L* | Freeze at assignment: deep-freeze `meta` (`fcMeta`) + `byName` records. Evidence other agents corroborate against must be tamper-evident. |
| :2339 | `collisionDropped` | L* | Freeze each push batch (or expose via copy-returning `droppedList()`); game never reads it back, so freezing is free. |
| :5804 | `buildSoundLog` | L | Same: copy-returning `soundLog()` or freeze-on-read snapshot; game pushes/shifts cap-50 on the same array today. |
| :5303, :5308, :5327, :5426-27, :5314, :5325-26, :5310 | `buildMode()`, `lastSaveOk()`, `gateVisualCount()`, `chalRun()`, `chalBest()`, `isRaidNight()`, `dayLengthFor()`, `survivalVehBlock()`, `repairCostOf()` | primitive/fn returns | Already OBSERVE-shaped (primitive returns can't alias). Keep as-is; no change. |
| :3992-3993 | `vehType`, `rigCat` | P-1w | **Getter-only** `defineProperty` reading `player.vehType`/`player.type` (:3990-91 are the real vars). Write attempt throws in strict mode instead of reading back as a fake vehicle swap. |
| :1216, :1264 | `riderVariant` | P-1w | Getter-only reading `currentRider`. |
| :5389, :5416 | `photoMode` | P-1w | Getter-only reading closure `photoMode`. |
| :5376 | `timeOfDay` | P-1w | Getter-only reading `TOD_ORDER[todIdx]`; note `saveShot` builds filename from it (:5404) — getter keeps that working, writes stop mattering. |
| :4610 | `baseColliders` | P-1w | Getter-only reading `baseTailPolys.length` (goes stale today when colliders rebuild without :4610 running). |
| :5408 | `lastShotLength` | P-1w | Getter-only (or keep writable — value is evidence-only; getter is cheaper to reason about). |
| :5316 | `raidBanner()` | D returns element | OBSERVE via text: return element **text/style scalars** snapshot, or keep live element under LIVE during migration (harness asserts `textContent`). Spec target: `raidBannerText()` string. |
| `survival_hud.js:368` | `window.__rswSurvivalPhase` | P side-global | Getter-only or move under `__rsw.snapshot().phase`. Write-inert today. |
| :7080-81, read :3465 | `window.__rswRectsSource` | P side-global | Leave (read once into `fcMeta`); document write-inert. Not on `__rsw`, out of contract scope. |
| `instancing.js:30` | `__rswInstancing` (userData key) | — | Reachable only via `blenderMap.userData`. LIVE-tier only (below); never a snapshot source. |

### DRIVE — narrow verbs only (existing surface, audited)

| Line | Verb | Notes / contract |
|---|---|---|
| :5320-5324 | `setSurvivalDay(n)` | **Exemplar.** Syncs closure var + mirror, clamps, returns value. Keep; label proofs mechanism-forced. |
| :5433 | `setManualPitch(d)` | Good narrow pattern (one field) — but undercut by live `manual` getter :5424. After migration, this is the *only* pitch channel. |
| :5317 / :4780 / :5967+ | `survivalDay` bridge | Game **reads** `__rsw.survivalDay` (`raidDayNow`). Stays writable, documented at assignment as drive input; persistence only moves on save paths (reload reverts — assert both halves). Prefer `setSurvivalDay` in new harnesses. |
| :5319 / :4785 / :4966 | `forceRaidNight` bridge | **The only `force*` probe on `__rsw`** (grep `force` in `game.js`: no `force*` functions; `forceSinglePass` hits are `three.module.js` internals). Boolean override polled by `isRaidNight`; stamped into report `forced:` (:4966). Recommend a named verb `setForceRaidNight(b)` alongside, keeping the boolean for back-compat during migration. |
| :5312-5313 | `resolveRaidNight()`, `runRaidNow()` | Commands. `runRaidNow` return value is currently the *live* stored report — copy it (see `lastRaidReport` above) so a drive verb doesn't hand back a writable alias. |
| :5328 | `grantResources` | The sanctioned wallet drive (vs poking `inventory.*`). |
| :5305-5307, :5336 | `basePlaceAt`, `baseRemoveSelected`, `baseRotateSelected`, `baseReset` | Coordinated wrappers (reset rebuilds colliders). Bare `base.tryPlaceAt/load` via the live `base` object bypasses shell archive+collider coordination — harnesses must use these verbs. |
| :5309, :5329 | `repairSelectedPiece`, `rebuildBaseColliders` | Narrow, keep. |
| :5330-5331 | `toggleGateAt`, `toggleSelectedGate` | Keep. |
| :5332 | `switchSite` | Shell wrapper (archives before switching). Keep — never `base.selectSite` bare. |
| :5311 | `applyDamage` | Keep; label mechanism-forced. |
| :5304 | `toggleBuild` | Keep. |
| :5429-5430, :5432 | `chalAdd`, `chalSet`, `resetChallenges` | :5422 comment admits `chalAdd/chalSet` "can force a completion" (payout). Keep verbs, label proofs. |
| :1265 | `setRiderVariant` | Keep (sanctioned swap vs writing `riderVariant` mirror). |
| :1446 | `startEmote` | Keep ("probes force emotes via this"). |
| :2452 | `pushOut`, `pushOutExtra` | Collision-adjacent drives; keep, labelled. |
| — (teleport) | `player.x/y/h` field writes | **Not a verb today.** Spec: add `teleport(x,y,h?)` verb under DRIVE (sets fields + clears velocity, returns snapshot) so teleports are greppable/labelled instead of indistinguishable from play. Until it lands, field writes on the LIVE `player` handle are the labelled-teleport channel (copyprobes §3.2). |

### LIVE — retained, re-read-every-time rule

| Line | Handle | Why live / rule |
|---|---|---|
| :286 | `renderer, scene, camera` | Visual capture + framing. Identity is the point. Harness rule: re-read per assertion; camera writes labelled (play mode overwrites next frame, paused/compare sticks — same probe, opposite truth by mode). |
| :2434 (:2452) | `input` | The drive channel (`input.ollie` etc., QA-checklist precedent). Re-read every time; **clear latched keys** after use or every later landing auto-tricks. Never `__rsw.input = {...}` (severs nothing, :2434 local binding). |
| :2451-2452 | `player, town, state, rigs` | LIVE **only during migration** (slice 2+ moves observe reads to `snapshot()`); teleports via LIVE `player.x/y` until `teleport()` verb lands. Then demote/remove. |
| :5302 | `base` (whole API object) | Its list/get getters already copy (`base.js:654,660,672-673,684`). Live object retained because harnesses call `base.listPieces()` counts etc. Rule: getters for observe, verbs (§DRIVE) for mutate — never `base.load/reset/selectSite` bare. |
| :2373 | `blenderMap` | Second hop to `userData.__rswInstancing` (`instancing.js:30`; sources/instanced/cells live arrays — corrupting breaks `restoreInstancing()`). Migration: move to `__rsw.live.blenderMap` (slice 3). |
| :1266 | `riderTemplates` | GLTF clone *sources*; mutating a template corrupts every future rig. No observe need beyond count — expose count in snapshot, move handle to LIVE. |
| :2078 | `minimap` canvas | Harness can paint over what it asserts on. LIVE with the re-read rule; snapshot alternative is canvas `toDataURL` length, not pixels. |
| :7096 | `townMeshes` | GLB-load hide loop (:2416) iterates this exact array; splicing pre-load changes what's hidden. LIVE during migration only. |
| :5291, :7024, :1791, :1924, :5423 | `inventory`, `survival`, `trafficCars/Graph`, `pedestrians`, `grindSpots` | LIVE during migration (harnesses read fields directly today — see Verdict counts). Demote to snapshot-only reads in slice 3 once `%TEMP%` harnesses opt in. |

## Copy helpers: `structuredClone` vs JSON precedent

**Precedent in-tree (all JSON/spread, zero `structuredClone` in `web/`):**

- `gateState` :5335 — `JSON.parse(JSON.stringify(gateOpenBySite))` (full deep copy, plain data).
- `photoTour` :5431 — spread for the `Set`-derived array, JSON for the object.
- `chalDone` :5428 — `[...chalDone]` (shallow, but elems are strings ⇒ deep).
- `survivalStore`/`siteArchives` :5318/:5334 — copy-by-construction (re-parse localStorage per call).
- `base.js` getters (:654, :660, :672-673, :684) — field-wise mapped copies with copied `cell`/`polygon_m` arrays. **This is the house style to generalize**: explicit field picks + `[...arr]` per nested array, not a generic clone.
- `Object.freeze` precedent: only `BASE_REASONS` (`base.js:23`) in first-party code.

**Decision: field-wise extraction + freeze, `structuredClone` only where the source is already plain data.**

| Shape | Helper | Why |
|---|---|---|
| Game objects w/ `Set`/methods/Three refs (`state.spots`, `player`, `trick`, survival sub-modules) | Field-wise pick + `[...set]` for Sets + `Object.freeze` (shallow + each array) | `structuredClone` throws on functions/Three objects and copies `Set`s faithfully but opaquely — a snapshot that silently includes whatever fields exist today is how `state` grows unwitnessed surface. Explicit picks are the contract. |
| Already-plain data (`gateOpenBySite`, `photoLife`, raid report, `instProbe`/`appliedOpts`) | `structuredClone(x)` if available, else JSON round-trip | One deep-copy helper `deepCopyPlain()` wrapping `(globalThis.structuredClone ? v=>structuredClone(v) : v=>JSON.parse(JSON.stringify(v)))`. Replaces the two inline JSON one-liners without behaviour change (both shapes are JSON-safe today). |
| Mixed (report w/ `lines[]`) | `deepCopyPlain` + freeze | Report is plain by construction (:4966, :4345 sanitizer). |

Illustrative only (NOT applied):

```js
// field-wise snapshot (OBSERVE), frozen
const SNAPSHOT = () => Object.freeze({
  player: Object.freeze({ x: player.x, y: player.y, z: player.z, h: player.h,
    v: player.v, type: player.type, vehType: player.vehType, lift: player.lift }),
  state: Object.freeze({ mode: state.mode, score: state.score, combo: state.combo,
    time: state.time, health: state.health, spots: Object.freeze([...state.spots]) }),
  trick: Object.freeze({ ...trick }),
  manual: manual ? Object.freeze({ kind: manual.kind, pitch: manual.pitch,
    vel: manual.vel, t: manual.t }) : null,
  survivalDay, chalDone: Object.freeze([...chalDone]),
});
window.__rsw.snapshot = SNAPSHOT;
```

Note the freeze tradeoff: frozen snapshots **throw** on consumer writes in
strict (module) code — that is the point (loud failure beats silent fake
evidence), but headless drivers written in sloppy mode would silently no-op
instead. Proof bar (§) asserts the throw from a strict probe.

## Top risks

1. **Live `state`/`player`/`town`/`trick` are the whole game** (:2451, :5423).
   Any proof touching mode/score/health/position/collision through them is
   unfalsifiable — the probe *is* the variable under test. This is the #1
   false-proof source and the main reason the OBSERVE tier exists.
2. **Mixed-contract flips** (`instancing` :2406↔:2411, `lastRaidReport` :5315
   pre/post-reload, `listSites` fallback): behaviour depends on *when/how*
   you read, so a pre-reload proof can be a different contract post-reload.
   Fixed in slice 1 — these are probe bugs, not harness habits.
3. **Write-inert mirrors read back as evidence** (`vehType`/`rigCat` :3992-93:
   harness writes `'atv'`, reads `'atv'`, asserts an ATV while still on a
   skateboard — `player.vehType/type` :3990-91 are separate vars). Same shape
   for `riderVariant`, `photoMode`, `timeOfDay` (logic reads `todIdx`).
   Getter-only conversion removes the trap class, not just the instances.
4. **Assignment no-ops**: `__rsw.trafficCars = []` / `__rsw.player = {...}`
   sever nothing (locals at :2434/:1645 unaffected) — confident wrong
   conclusions in both directions (manufactured proof or phantom bug).
5. **Held-reference staleness** on the two live getters (`manual`/`grind`
   :5424-25 across `null` swaps :3997): a step-through harness holding
   `const m = __rsw.manual` asserts on a dead object after a bail.
   Snapshot-values-at-read-time (OBSERVE) eliminates this; LIVE rule
   (re-read every assertion) contains it during migration.
6. **Evidence-only objects are writable** (`guardCensus` :3833,
   `trafficStats` :1786, `collisionDropped` :2339, `buildSoundLog` :5804):
   no game corruption, but a second agent on the same page "corroborates"
   the first agent's edited numbers. Freeze-at-assignment gives evidence
   integrity for free (game never reads these back).
7. **Bridge persistence split**: `survivalDay` write is a real in-page input
   (`raidDayNow` :4780) but the store only moves on save paths — reload
   silently reverts. A raid proof passing in-page and vanishing on reload
   with no error is the nastiest false-*failure* this surface produces.
8. **Harness breakage from over-eager migration**: `%TEMP%` runners read live
   fields pervasively (Verdict counts). A breaking change (removing live
   handles, freezing `__rsw` itself) strands running proof scripts with no
   in-repo copy to fix. Hence additive-first ordering below; `__rsw` is
   assigned through play (`survival` :7024, `townMeshes` :7096) so
   `Object.preventExtensions` needs pre-declared slots first — do not freeze
   naively.

## Slice order (migration without breaking running harnesses)

**Slice 0 — contract doc + tripwire (no behaviour change).**
Contract comment at :286 and the :2451/:5421 blocks naming the three tiers,
linking this spec. Static tripwire test (seedstate-lane precedent):
every `window.__rsw.<name> =` / `Object.assign(window.__rsw,…)` /
`defineProperty` site in `web/` must appear in a checked-in classification
table (name → tier). New probe lands classified or CI-red. Harness lint for
`%TEMP%` patterns: forbid `__rsw.(state|player|town|trick|inventory|
survival|trafficCars|pedestrians)\.\w+\s*=` outside labelled-teleport/
`input.*` allowlist (zero in-repo hits today — free to adopt).

**Slice 1 — fix the mixed contracts (probe bugs, behaviour-preserving).**
`instancing`: single copy path at :2406/:2411/:2414 incl. `appliedOpts` copy.
`lastRaidReport()` + `runRaidNow()` return copies in-memory. `listSites`
fallback copies. Freeze `guardCensus`, `trafficStats`, `collisionDropped`
push-batches at assignment. All value-identical for honest readers; only
mutators notice. Safe to land under running harnesses.

**Slice 2 — additive OBSERVE + DRIVE surface.**
Add `__rsw.snapshot()` (frozen, field-wise, §Copy helpers), `manualSnap()`/
`grindSnap()` values, evidence snapshots (`soundLog()` copy, census counts),
getter-only mirrors (`vehType`, `rigCat`, `riderVariant`, `photoMode`,
`timeOfDay`, `baseColliders`), `teleport(x,y,h)` and `setForceRaidNight(b)`
verbs. Live handles stay exactly as-is. `%TEMP%` harnesses opt in lane by lane;
new proofs must use snapshot reads.

**Slice 3 — demote LIVE (only after `%TEMP%` harnesses migrated).**
Move retained live handles under `__rsw.live.*` (or `?probe=live` gate):
`player, town, state, trick, rigs, trafficCars, trafficGraph, pedestrians,
grindSpots, inventory, survival, riderTemplates, townMeshes, buildSoundLog,
blenderMap`. Top-level `__rsw` keeps observe copies + drive verbs only.
Convert late assignments to pre-declared slots, then consider
`Object.preventExtensions(window.__rsw)` post-boot. Promote the slice-0
tripwire to a release gate.

## Proof bar (boss/browser turn — not run in this lane)

Aliasing scenarios; each is a one-liner a console driver can plausibly type.
A slice passes only when its controls hold **and** honest-read values are
byte-identical to the live reads they replace.

1. **Copy negative controls (OBSERVE):** mutate every field of `snapshot()`,
   `gateState()`, `photoTour()`, `chalDone()` returns (incl. nested arrays:
   `spots`, `run`, `speeds`) → throws in strict mode (frozen) or next call
   byte-identical; game state unchanged. `gateState/photoTour/chalDone`
   already hold by construction — prove it, hold `snapshot()` to the same bar.
2. **Mixed-contract controls (slice 1):** mutate `lastRaidReport()` result
   pre-reload → stored report + next read unchanged; repeat post-reload.
   Mutate `instancing` fields on success `:2406`, error `:2411` and off
   `:2414` paths → next read unchanged (incl. nested `appliedOpts`).
   Mutate `listSites()` fallback result → next call unchanged.
3. **Score manufacture:** `__rsw.state.score = 5000` under the LIVE handle is
   labelled mechanism-forced; the same write via `snapshot().state.score`
   throws / no-ops. `state.spots` fake-visit via snapshot impossible
   (`[...set]` copy).
4. **Teleport stamp:** `__rsw.player.x/y = spot` (labelled teleport) stamps
   the photo spot (`photoTourStampCheck` :1324) and is reported as teleport
   proof, not travel proof; via `teleport()` verb (slice 2) same assert,
   greppable. `photoTour()` post-teleport shows the stamp only when the
   teleport was driven, not when merely observed.
5. **Assignment no-op:** `__rsw.trafficCars = []` leaves cars in scene;
   `__rsw.player = {...}` leaves the real player in scene (assert both,
   document as known trap until slice 3 removes the temptation).
6. **Held-ref staleness:** `const m = __rsw.manual` across a bail: `m.pitch`
   frozen-at-read, fresh `__rsw.manual` is `null`, `snapshot().manual` is
   `null`, `manualSnap()` taken before bail still shows pre-bail pitch.
7. **Clock jump:** `__rsw.survival.cycle = 0.85` (LIVE, migration only) reaches
   night visuals without the clock running — labelled mechanism proof;
   `snapshot().survival.cycle` is read-only evidence of the same value.
8. **Mirror read-back:** `__rsw.vehType = 'atv'` throws (getter-only,
   slice 2+) or is documented inert (pre-slice-2); vehicle stays a skate
   (`player.vehType` :3990). Repeat for `rigCat`, `photoMode`, `timeOfDay`.
9. **Bridge both halves:** `__rsw.survivalDay = 4` flips `isRaidNight()`
   in-page (:4785) **and** reverts on reload (store untouched until save
   path). `forceRaidNight` same shape; report `forced:true` stamp (:4966)
   present only while the bridge/verb is set.
10. **Evidence forgery:** after slice 1, mutating `guardCensus.byName`,
    `trafficStats.speeds`, `collisionDropped`, `buildSoundLog` throws or
    next read is unchanged — a second reader corroborates real numbers.
11. **Tripwire:** classification test green; grep audit of `web/` for
    `__rsw` assignments matches the table exactly (count + names + tier).
12. **No regression:** existing probe shapes unchanged (`input.ollie` drive,
    `photoTour()` shape, `gateState()` shape, `base.listPieces()` counts,
    `%TEMP%` runner results.json check-for-check) — copies value-identical
    to the live reads they replace. Phone/browser perf never established by
    desktop checks (repo rule).
