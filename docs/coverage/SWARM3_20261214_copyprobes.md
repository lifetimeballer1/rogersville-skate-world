# SWARM3 (2026-12-14) — `__rsw` copy-vs-live probe precedent audit

**Scope:** every `window.__rsw` exposure in shipped code at HEAD `33ca7a0`
(grep-verified over `web/`; `tests/` + `tools/` contain **zero** `__rsw`
consumers today, so all current consumers are console/headless-browser
drivers). No browser run, no code edits — audit only.

**Brief drift note:** the lane brief cited `photoTour :5409` / `:5320` /
`:2436-2439` from an earlier HEAD. At `33ca7a0` those are `:5431` /
`:5335` (`gateState`, same block) / `:2451-2454`. All lines below are `33ca7a0`.

## Verdict

**Inconsistent, live-dominant, no stated contract.** The majority of
`__rsw` observe-probes are live, writable aliases of game-owned objects
(`player`, `state`, `town`, `inventory`, `survival`, `base`, arrays of
cars/peds, Three handles). A minority are copy-returning, and the copies
are of three different provenances: (a) deliberate one-liners
(`gateState`, `photoTour`, `chalDone`), (b) copy-by-construction
(fresh `JSON.parse` of localStorage per call: `survivalStore`,
`siteArchives`), and (c) a separate module's house style (`base.js`
list/get getters all copy). One block says the quiet part out loud —
`:5421-5422` "live state/manual/challenge handles" — so live exposure is
intentional for driving, but **nothing distinguishes drive-intent from
observe-intent per probe**, and there is no `Object.freeze` /
`structuredClone` anywhere in `web/game.js` (grep: only
`three.module.js` internals and `base.js:23` `BASE_REASONS`).
Result: a harness can accidentally graduate from *observing* a proof to
*manufacturing* it, in either direction (mutating live state, or writing
to a dead mirror / severed local binding and reading back a lie).

## Glossary (6)

| Term | Meaning |
|---|---|
| **Live handle** | `__rsw.x` *is* the game object/array; field writes mutate the game. |
| **Copy-returning probe** | Function returning a fresh object/array per call; writes to the result cannot reach the game. |
| **Live getter** | `defineProperty` with only `get:`; the `__rsw` slot can't be reassigned, but the returned object is still the live one. |
| **Drive probe** | Intentional mutation verb (`basePlaceAt`, `setSurvivalDay`, `chalAdd`…). Legal, but any proof through it is *mechanism-forced*, never emergent. |
| **Primitive mirror** | Number/string/bool copied onto `__rsw`. One-way mirrors are write-inert (game keeps its own var); **bridges** are read back by the game (`survivalDay`, `forceRaidNight`) and are drive probes in disguise. |
| **Frozen-by-convention** | Object the game never touches again after assignment, so aliasing can't corrupt the game — only the *evidence*. No actual freeze; safety is an accident of later code. |

Classes used below: `L` live · `G` live getter · `C` copy-returning ·
`P` primitive (subscripted `1w` one-way / `2w` bridge) · `F` function/command ·
`D` DOM/Three live handle.

## Exposure inventory (`web/game.js` unless noted)

### Three / DOM handles — `D`, live by necessity

| Line | Exposure | Class | Risk note |
|---|---|---|---|
| :286 | `renderer, scene, camera` | D/L | Camera pos/fov and scene graph writable; framing proofs can be manufactured (see §Scenarios 8). |
| :2078 | `minimap` canvas | D/L | Harness can paint over the minimap it's asserting on. |
| :2373 | `blenderMap` | D/L | Second hop: `blenderMap.userData.__rswInstancing` record (`web/instancing.js:30,230` — sources/instanced/cells live arrays) reachable only through here; corrupting it breaks `restoreInstancing()`. |
| :5316 | `raidBanner()` → element | D | Returns live DOM node; text/style writes are visible proof-fakes. |
| :1266 | `riderTemplates` | L | GLTF clone *sources*; mutating a template scene corrupts every future rig built from it. |

### Live game-state handles — `L` (the core problem)

| Line | Exposure | Class | Mutation reaches |
|---|---|---|---|
| :2451-2452 | `player`, `town`, `state`, `input`, `rigs` | L | Position/heading/velocity; collision arrays `town.buildings/buildingBB/roads/spawn`; mode/score/health/Set `state.spots`; drive flags; all rig mixers/actions. Comment :5421 calls these "live handles" by design. |
| :5423 | `state` (again), `trick`, `trafficCars`, `grindSpots` | L | Same `state` ref as :2452 (duplicate exposure, same alias). `trick` fields feed scoring. |
| :1791 | `trafficCars`, `trafficGraph` (+ `trafficStats`, see below) | L | Cars' `speed/cruise/x/y`, graph nodes/edges. Re-exposed at :5423. |
| :1924, :2041 | `pedestrians` | L | Ped objects (`s, dir, speed, path, mixer`). |
| :5291 | `inventory` | L | Wallet fields; bypasses debit/save paths entirely. |
| :5302 | `base` (whole module API object) | L | `tryPlaceAt/removeAt/load/reset/selectSite…` mutate layout/storage; bypasses shell collider-rebuild coordination. (Its *list* getters copy — see precedents.) |
| :7024 | `survival` (`{hud, entrance, night, loot, objectives, cycle, banked, swarm}`) | L | `cycle` assignment is a known clock-jump (skyhoist lane); loot/objective internals writable. |
| :2339 | `collisionDropped` | L* | Live array, but game never reads it back → frozen-by-convention* for the game, live for evidence. |
| :5804 | `buildSoundLog` | L | Game pushes/shifts (cap 50) on the same array; harness pops/splices rewrite history. |
| :7096 | `townMeshes` | L | The GLB-load hide loop (`:2416`) iterates this exact array; splicing it before load changes what's hidden. |
| :3833 | `guardCensus = {meta: fcMeta, byName: fcByName}` | L* | Fresh literal, but `meta`/`byName` are the build-time objects themselves; post-build they are read-only by convention only. |
| :1786-1791 | `trafficStats` | L* | Snapshot *values* computed once (incl. `speeds[]`), object itself live and unowned afterwards. |
| :2406 / :2411,2414 | `instancing` | C/L mixed | Success path: `Object.assign({}, stats, instProbe)` shallow-fresh copy (nested `appliedOpts` still aliases `instOpts`/`INSTANCING_DEFAULT_OPTS`). Error/off paths: `instProbe` itself, live. Same probe, two contracts. |

### Live getters — `G`

| Line | Exposure | Class | Note |
|---|---|---|---|
| :5424 | `manual` | G→L | Getter-only (no setter; assignment throws in strict module code), but returned object is the live `{kind,pitch,vel,t}`. Exists so the handle survives `manual=null` swaps (:2465, :3997) — any ref a harness *holds* across a swap is a stale alias to a dead object. |
| :5425 | `grind` | G→L | Same pattern for `{spot,…,t}` grind carry-over. |

### Copy-returning probes — `C` (the precedents to generalize)

| Line | Probe | Mechanism |
|---|---|---|
| :5335 | `gateState()` | `JSON.parse(JSON.stringify(gateOpenBySite))` — full deep copy of plain data. |
| :5431 | `photoTour()` | `{run:[...photoRunVisited], life: JSON deep copy}` — spread for the Set, JSON for the object. |
| :5428 | `chalDone()` | `[...chalDone]` — shallow, but elements are strings ⇒ effectively deep. |
| :5318 | `survivalStore()` | `loadSurvivalStore()` (:4355) re-parses + re-sanitizes localStorage on *every call*; fresh object, fresh `emptied[]`, sanitized report. Copy by construction. |
| :5334 | `siteArchives()` | `loadSiteArchives()` (:4554) fresh `JSON.parse` per call. Same. |
| :5333 | `listSites()` | `base.listSites()` (`base.js:660`) maps `{...s, polygon_m: copied}` — **except** fallback `baseSitesList` (:5009) returns the live array when `base` is absent. Mixed. |
| via :5302 | `base.listPieces/getSite/listTypes/getSelected/serialize` | `base.js:673,654,672,684,416` — every list/get returns mapped copies with copied `cell`/`polygon_m`. The module's house style is copy-on-read; only the API object itself is live. |
| :2406 | `instancing` (success path) | Shallow fresh object (see mixed note above). |

Primitive-returning read functions behave as copies: `buildMode()` :5303,
`lastSaveOk()` :5308, `gateVisualCount()` :5327, `chalRun()` :5426,
`chalBest()` :5427, `isRaidNight()` :5314, `dayLengthFor()` :5325,
`survivalVehBlock()` :5326, `repairCostOf()` :5310, `ground()` :2453.

### Mixed / two-way probes — highest false-proof risk

| Line | Exposure | Class | Why |
|---|---|---|---|
| :5317, :4780, :5967… | `survivalDay` | P-2w bridge | Game **reads** `__rsw.survivalDay` (`raidDayNow`) and mirrors its closure var back on transitions. Harness write = game input. Also see `setSurvivalDay` :5320 (the sanctioned synced setter). |
| :5319, :4785, :4966 | `forceRaidNight` | P-2w bridge | Boolean the game polls to force raid nights; no closure mirror at all. Pure override flag. |
| :5315 | `lastRaidReport()` | C/L mixed | In-memory: returns the **live** report object (`:4967`, incl. `lines[]`). After reload: `loadSurvivalStore().lastReport`, a fresh sanitized copy. Same probe, contract flips with page lifetime. |
| :5313, :5312 | `runRaidNow()`, `resolveRaidNight()` | F | Commands; their returned report is the live object just stored at `:4967` until reload. |
| :5376, :5404 | `timeOfDay` | P-1w (+filename) | Mirror of preset name; game logic uses `todIdx`. Harness writes are inert *except* `saveShot` builds the download filename from it. |
| :3992-3993 | `vehType`, `rigCat` | P-1w mirrors | Writing them does **not** change the vehicle (`player.vehType/type` are separate, :3990-91). Inverse trap: harness "sets" vehicle, reads back its own write, asserts a swap that never happened. |
| :1216, :1264 | `riderVariant` | P-1w mirror | Same pattern vs `currentRider`. |
| :5389, :5416 | `photoMode` | P-1w mirror | Same vs closure `photoMode`/`setPhotoMode`. |
| :4610 | `baseColliders` | P-1w mirror | Count mirror; goes stale whenever colliders rebuild without this line running (remerge lane) — evidence lie, not game corruption. |
| :5408 | `lastShotLength` | P-1w mirror | Number mirror of last capture length. |
| :3465, :7080-81 | `window.__rswRectsSource` | P side-global | String tag for the rects race; write-inert (read once into `fcMeta` at :3465). |
| `survival_hud.js:368` | `window.__rswSurvivalPhase` | P side-global | String mirror of phase label; write-inert. |
| `instancing.js:30` | `__rswInstancing` userData key | — | Not on `window.__rsw`; reachable only via `blenderMap.userData` (above). |

### Drive/command probes — `F` (intentional mutation; label proofs accordingly)

`setRiderVariant` :1265 · `startEmote` :1446 · `pushOut/pushOutExtra` :2452 ·
`toggleBuild` :5304 · `basePlaceAt/baseRemoveSelected/baseRotateSelected`
:5305-5307 · `repairSelectedPiece` :5309 · `applyDamage` :5311 ·
`resolveRaidNight/runRaidNow` :5312-5313 · `setSurvivalDay` :5320 (the
*good* pattern: named setter that syncs closure var + mirror, :5320-5324) ·
`grantResources` :5328 · `rebuildBaseColliders` :5329 ·
`toggleGateAt/toggleSelectedGate` :5330-5331 · `switchSite` :5332 ·
`baseReset` :5336 · `chalAdd/chalSet` :5429-5430 (comment :5422 admits they
"can force a completion" — i.e. payout) · `resetChallenges` :5432 ·
`setManualPitch` :5433 (good narrow pattern: one named field, not the
whole `manual` object — yet `manual` itself is also exposed live at :5424,
undercutting it).

## Aliasing incident scenarios

*Scenarios, not observed incidents — no harness exists in-repo to have
caused one yet. Each is a one-liner a console driver can plausibly type.*

1. **Score manufacture.** `__rsw.state.score = 5000` (or `state.mode='play'`,
   `state.health=100`) then assert scoring/survival-needs UI. Proves the
   HUD renders the field you typed, nothing else. `state.spots` (a live
   `Set`, :109) likewise accepts fake spot visits JSON can't even copy.
2. **Teleport stamp.** `__rsw.player.x/y = spot.x/y` then wait a frame:
   `photoTourStampCheck` (:1324) proximity-stamps the photo spot. The
   own-motion guard (:1322) blocks *compare-mode* teleports, not this one.
   Stamp proven; travel never happened.
3. **Latched input.** QA checklist precedent (`docs/REBUILD4_QA_CHECKLIST.md`)
   drives `__rsw.input.ollie`. Forgetting to clear it leaves a stuck key:
   every later landing auto-tricks. Break counterpart: reassigning
   `__rsw.input = {...}` severs nothing (local `input` binding unaffected
   — :2434) and the harness debugs a probe that isn't connected.
4. **Wallet poke.** `__rsw.inventory.wood += 999` → place a fence → debit
   path "proven". No debit, no `saveInventory()`; reload loses the wood
   and the persistence proof inverts into a false failure.
5. **Shell bypass.** `__rsw.base.tryPlaceAt(...)` / `base.load(...)` mutate
   the layout without the shell's archive + `rebuildBaseColliders()`
   coordination (:5336's wrapper exists precisely because bare calls
   desync). Screenshot shows a piece with no collider — walk-through
   presented as a bug, or collider presented as proof.
6. **Array surgery.** `__rsw.trafficCars.length = 0` (or pedestrians) for a
   clean screenshot permanently deletes ambient actors for the page
   lifetime; `town.buildings.splice(...)` edits collision for every
   later probe in the session. Inverse: `__rsw.trafficCars = []` does
   **nothing** to the game (local binding), cars remain, harness concludes
   "probe broken" and files a phantom bug.
7. **Stale manual/grind alias.** `const m = __rsw.manual` held across a
   bail (`manual=null`, :3997): `m.pitch` now reads a dead object forever.
   A step-through harness asserting "pitch held at balance point" after
   the bail is reading its own snapshot-from-yesterday. The getter
   (:5424) only helps harnesses that re-read `__rsw.manual` each frame.
8. **Camera framing.** `__rsw.camera.position.set(...)` /
   `camera.fov = 75` for a "compare" shot: in play mode `updateCamera`
   overwrites it next frame (proof evaporates); in paused/compare it
   sticks (proof manufactured). Same probe, opposite truth by mode.
9. **Clock jump.** `__rsw.survival.cycle = 0.85` reaches night visuals
   without the clock ever running (already flagged in the skyhoist
   lane). Dawn-ordering proofs built on it prove assignment, not order.
10. **Evidence forgery (frozen-by-convention).** Mutating
    `__rsw.guardCensus.byName`, `__rsw.trafficStats.speeds`,
    `__rsw.collisionDropped`, or `__rsw.buildSoundLog` changes no game
    behaviour — so a second agent/probe reading the same page later
    "corroborates" the first agent's edited numbers. Multi-agent
    same-page runs are exactly where this bites.
11. **Bridge confusion.** Writing `__rsw.survivalDay = 4` *is* a real
    input (`raidDayNow` :4780 reads it), but the persisted store day
    only moves on save paths; reload silently reverts. A raid proof can
    pass in-page and vanish on reload with no error anywhere.
    `forceRaidNight` (:4785) is the same shape with no setter at all —
    sanctioned in specs as a probe override, but indistinguishable in
    code from an accident.
12. **Mirror read-back.** `__rsw.vehType = 'atv'`; `__rsw.vehType` reads
    `'atv'`; harness asserts ATV behaviour. Vehicle is still a skate
    (:3990 separate var). Also applies to `rigCat`, `riderVariant`,
    `photoMode`, `timeOfDay` (logic reads `todIdx`, not the mirror).

## Top risks

1. **Live `state`/`player`/`town`/`trick` are the whole game.** Any proof
   touching mode, score, health, position, or collision through them is
   unfalsifiable — the probe *is* the variable under test (:2451-2454, :5423).
2. **Duplicate + mixed-contract probes** (`state` ×2; `instancing`,
   `lastRaidReport`, `listSites` each flip copy↔live by path/lifetime):
   behaviour depends on *when/how* you read, so a proof that passed
   pre-reload can be reading a different contract post-reload.
3. **Assignment no-ops** (`__rsw.trafficCars = []`, `__rsw.player = {...}`,
   `__rsw.vehType = …`): silent, plausible, and produce confident wrong
   conclusions in both directions (manufactured proof or phantom bug).
4. **Held-reference staleness** for the two live getters (`manual`,
   `grind`) across `null` swaps — the exact failure mode a
   step-through/mid-step harness is most likely to hit.
5. **Evidence-only objects are writable**, so shared-page multi-agent
   corroboration (census, stats, dropped-collision log, sound log) has
   no integrity.
6. **No freeze, no dev gate:** `__rsw` is always on in the shipped page
   (`:286`), unfreezable by consumers, and its drive verbs
   (`chalAdd`, `grantResources`, `applyDamage`, `base.*`) are one
   console line from revenue/state fabrication in any shared session.

## Recommended snapshot contract

Three tiers, named by intent — the codebase already contains one
exemplar of each (`setSurvivalDay` :5320 drive, `gateState` :5335 copy,
`base.js` copy-on-read getters):

- **OBSERVE → copy-returning snapshot functions.** Plain-data snapshots
  built field-by-field (`{x,y,z,h,v,type,vehType}`, mode/score/health…,
  `chalDone:[...]`, tour), fresh per call, `Object.freeze`d (object +
  arrays) so consumer writes throw in strict mode instead of silently
  landing. Three/DOM objects are *extracted* (position/vector arrays),
  never cloned whole. Field-wise extraction also solves `state.spots`
  (a `Set` JSON can't copy) and `manual/grind` (snapshot `kind/pitch/t`
  values at read time, immune to the later `null` swap).
- **DRIVE → named narrow verbs only.** Mutation happens through verbs
  (`setSurvivalDay`, `setManualPitch`, `basePlaceAt`…), each documented
  as mechanism-forcing. No whole-object handles for state that has a
  verb. Proofs through drive verbs must be labelled mechanism-forced
  (precedent: SWARM qa lane's "labelled mechanism proof" for
  `setSurvivalDay`).
- **LIVE → retained only where identity is the point** (`renderer/
  scene/camera` for visual capture, `input` as the drive channel, DOM
  banner/minimap, `base` API object because its getters already copy).
  Harness rule for live handles: **re-read through `__rsw` at every
  assertion; never hold a reference across frames/events; never assign
  `__rsw.<name> =` (severs nothing, proves nothing); mutate only named
  drive fields** (`input.*`, labelled teleports on `player.x/y/h`).
- **Mirrors → getter-only or documented bridges.** One-way primitive
  mirrors (`vehType`, `rigCat`, `riderVariant`, `photoMode`,
  `timeOfDay`, `baseColliders`) become `defineProperty` getters with no
  setter, so a stray write fails loudly instead of reading back as
  evidence. The two bridges (`survivalDay`, `forceRaidNight`) stay
  writable but are documented *at the assignment site* as drive inputs,
  with persistence caveats.

## Slices

### S — document + lint (no behaviour change)

- Contract comment at `:286` and at the `:2451`/`:5421` blocks naming
  the three tiers; this inventory linked from both.
- Static tripwire test (seedstate-lane precedent): every
  `window.__rsw.<name> =` / `Object.assign(window.__rsw,…)` /
  `defineProperty` site in `web/` must appear in a checked-in
  classification table (name → tier). New probe lands classified or
  CI-red.
- Harness lint: forbid `__rsw.(state|player|town|trick|inventory|
  survival|trafficCars|pedestrians)\.\w+\s*=` and
  `__rsw\.\w+\s*=\s*(\[\]|\{\})` in `tools/`/`tests/` drivers (zero
  hits today — free to adopt). Allowlist: `input.*`, labelled teleports.
- Proof-labelling rule in QA docs: any assertion downstream of an `F`
  probe (or `survivalDay`/`forceRaidNight`/teleport writes) is labelled
  mechanism-forced.

### M — copy-ify the observe surface

- Add `__rsw.snapshot()` (field-wise, frozen) covering player/state/
  trick/manual/grind/survivalDay/chalDone/photoTour/gateState — most
  pieces already exist as copy precedents (`gateState` :5335,
  `photoTour` :5431, `chalDone` :5428) and are simply composed.
- Make the mixed probes single-contract: `instancing` error/off paths
  use the same `Object.assign({}, …)` copy as :2406 (and copy
  `appliedOpts`); `lastRaidReport()` returns a copy in-memory too
  (or always via `loadSurvivalStore()` sanitizer); `listSites()`
  fallback copies `baseSitesList`.
- Freeze the frozen-by-convention evidence at assignment:
  `Object.freeze` on `guardCensus` literal (deep-freeze `meta`/`byName`
  records), `trafficStats`, and each `collisionDropped` push-batch —
  evidence a second reader can trust.
- Convert one-way mirrors to getter-only `defineProperty`
  (`vehType`, `rigCat`, `riderVariant`, `photoMode`, `timeOfDay`,
  `baseColliders`, `riderVariant`).

### L — tiered namespace / dev-gated live handles

- Move retained live handles under `__rsw.live.*` (or a `?probe=live`
  gate) once harnesses migrate: `player`, `town`, `state`, `trick`,
  `rigs`, `trafficCars`, `trafficGraph`, `pedestrians`, `grindSpots`,
  `inventory`, `survival`, `riderTemplates`, `townMeshes`,
  `buildSoundLog`, `blenderMap`. Top-level `__rsw` keeps observe copies
  + drive verbs only.
- Consider `Object.preventExtensions(window.__rsw)` after boot
  completes — **tradeoff:** late assignments exist during play
  (`buildSoundLog` :5804, `survival` :7024, `townMeshes` :7096,
  mirror writes throughout), so this needs those converted to
  pre-declared slots first; do not freeze naively.
- Ship/static guard: assert the S-tier classification table still
  matches `web/` after any probe change (tripwire from S promoted to
  release gate).

## Proof bar (boss/browser turn — not run in this lane)

1. **Copy negative controls:** mutate every field of a `gateState()` /
   `photoTour()` / `chalDone()` / `snapshot()` return (incl. nested
   arrays) → next call byte-identical; game state unchanged. (First
   three already hold by construction — prove it, then hold the new
   snapshot to the same bar.)
2. **Mixed-contract controls:** mutate `lastRaidReport()` result
   pre-reload → stored report + next read unchanged; repeat
   post-reload. Mutate `listSites()` fallback result → next call
   unchanged. Mutate `instancing` on error/off path → unchanged.
3. **Live-handle controls (documented, labelled):** labelled teleport
   (`player.x/y`) stamps a photo spot and is reported as teleport
   proof, not travel proof; `__rsw.trafficCars = []` leaves cars in
   scene (assignment no-op assert); held `manual` ref across a bail
   shows stale pitch while fresh `__rsw.manual` is `null`.
4. **Mirror controls:** `__rsw.vehType = 'atv'` either throws
   (getter-only, post-M) or is documented inert; `__rsw.survivalDay`
   write flips `isRaidNight()` in-page and reverts on reload
   (bridge assert, both halves).
5. **Tripwire:** classification test green; grep audit of `web/` for
   `__rsw` assignments matches the table exactly (count + names).
6. **No regression:** existing probe paths in QA checklists
   (`input.ollie` drive, `photoTour()` shape, `gateState()` shape,
   `base.listPieces()` counts) unchanged in shape — copies are
   value-identical to the live reads they replace.
