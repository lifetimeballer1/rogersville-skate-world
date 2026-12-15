# Swarm contracts — Survival base and loot loop

Status: **Phase 3 live fan-out.** Workers build in their own worktrees. The Lead merges one at a time and pushes after each green check.
Date: 2026-12-15. Owner: Lead chat (`feat/rogersville-skate-world`).
Source plan: owner's master plan summary (`rogersville-master-prompt-plan.md`, jesce 15:42).
Rules followed: `AGENTS.md` and the `pstack-agent-direction` skill (goal first, data shape before code, one owner per file, proof by running, short reports with PASS / ISSUES / BLOCKED).

This file is the single source of truth for module boundaries, shared IDs, events, the save change, file ownership and fences. If this file and an older design doc disagree, this file wins for swarm work. The Lead updates this file only.

---

## 0. Working rules for every worker

- **Goal and smallest change.** Build only the slice named in your brief. Do not touch work owned by another worker.
- **Shape before code.** Read your section here, then write down your module's data shapes and exported API before you code. Match the signatures here or ask the Lead first.
- **One file, one writer.** Never edit a file you do not own. `web/game.js` is Lead-only. Do not edit `index.html` or `.github/workflows/pages.yml`.
- **No git actions.** Workers do not commit, push, deploy, rebase or reset. The Lead merges, commits and pushes.
- **No new storage writes.** Workers return plain serializable slices and `{ok, reason, message}` results. Only the Lead's `web/survival_save.js` reads or writes survival profile storage. Do not add `localStorage` keys.
- **Errors go to the HUD.** Return `{ok:false, reason, message}` and/or emit `error:hud` with a short message. Never let an error be console-only. Never throw into the frame loop. Missing data must not stop the page from loading.
- **Prove it by running.** Each worker runs its own check. Keep a short report: PASS, ISSUES or BLOCKED; files changed; exact commands run and result; what was not checked. No long logs.
- **Fences are hard.** A worker who cannot meet a fence reports BLOCKED. Do not work around a fence.

### 0.1 Pre-fan-out Lead prep (done once, before workers start)

These are mechanical Lead tasks. They do not change gameplay:

1. Extract the house kit from `web/base_build.js` into `web/base_house.js`: `HOUSE_TYPES`, `houseOverlapAllowed`, `validateHousePlacement`, `roofSideCount`, `createHouseKit` and their helpers. `web/base_build.js` keeps the controller/UI. `web/game.js` imports `createHouseKit` from `web/base_house.js`. This gives STRUCTURE and BUILD-FEEL separate files.
2. Add `web/ids.js` (frozen shared IDs from §3) and `web/prng.js` (seeded PRNG from §3.10). Lead owns both.
3. Add `web/survival_save.js` API shell for the v2 profile and migration. Lead owns it.

---

## 1. Recon: current ground truth (verified 2026-12-15)

Baseline read: `web/base.js`, `web/base_build.js`, `web/base_tiers.js`, `web/base_storage.js`, `web/night_raid.js`, `web/scavenge.js`, `web/loot_places.js`, raid/swarm/survival code in `web/game.js`, `data/game/base_*.json` and the main design/API docs. Remote tip at recon: `1edc424` (includes `ad81911`, Slice 2).

### 1.1 What ships now

| Area | Live behaviour |
|---|---|
| Day clock | Survival is untimed; `dayLengthFor(day)` = 240 s Day 1, 210 s Days 2–4, 120 s Day 5+. `SWARM_NIGHT_AT = 0.8`. Dawn advances the persisted day. |
| Base sites | 8 records in `data/game/base_sites.json`: 1 `estimated` placeholder (`us72-strip-placeholder`) and 7 `survey-estimated` sites, none `measured`. Claim, move, switch, archive and restore are live. |
| Base pieces | 12 types in `data/game/base_pieces.json`: `floor`, `wall`, `door`, `roof`, `campfire`, `bedroll`, `stash`, `fence`, `gate`, `workbench`, `water_collector`, `garden_plot`. 2 m grid, 0.5 m pointer snap, 90° rotation. Walls/doors on floor edges; roofs need a floor and 2 wall/door sides. |
| Piece tiers | Per-piece tier 1–3: `Camp`, `Scrap Metal`, `Painted Steel`. HP ×1, 1.5, 2. Upgrade costs grow in metal; total invested is build + upgrades. Refund = floor(total invested × hp/maxHp). Repair = ceil(total invested × missing fraction × 0.5) per resource, at least 1 metal. |
| Cap and rendering | `BASE_MAX_PIECES = 64` per site. Old builders merge by material; rubble has its own merged set (≤5 more); new GLB pieces clone as one group each. `getDrawCalls()` counts merged sets + model clones. |
| Damage and repair | Shell applies damage through batched `serialize → mutate → load`, then `save()` (D6: revert and charge nothing on save failure). Rubble stays at `hp: 0`, draws squashed, does not collide, and persists across reload. Repair, repair all, and per-piece upgrade are live. |
| Stash and recipes | `rsw.base.stash.v1` holds per-site `{wood, metal, cloth, food, water, parts}` and mirrors carried wallet/haul while the player is on the claimed lot with an intact stash. Workbench recipes: `bandage` (Tier 1, 2 cloth, +25 health), `field_repair` (Tier 2, 3 metal, +30 HP to damaged pieces), `harden` (Tier 3, 4 metal + 2 cloth, weakest tier<3 barrier +1 tier). |
| Loot | `scavenge.js` draws 10 route nodes from `planRouteNodes` (max 10, spacing 55 m). 5 node kinds: crate, fridge, toolbox, duffel, fuelcan. Search is one tap, 0.4 s ring, 6 m start reach, 9 m prompt reach, 14 m leash. Rarity is rolled by `loot_places.js`: 3 levels (`common`, `uncommon`, `rare`), 5 place types mapped from the 5 kinds. Haul keys: `wood`, `scrap`, `food`, `water`, `meds`, `fuel`, `parts`. `syncHaulToInventory` transfers only `wood→wood` and `scrap→metal` (1:1, haul decremented); `meds`, `food`, `water`, `fuel`, `parts` stay in haul. Fuel cans fill the vehicle tank. |
| Hollow swarm | Night swarm in Lead-owned `game.js`: spawn every 4.5 s, cap `min(18, 3 + day*2)`, chase on foot, hit for 10 every 1.2 s at contact, Use swing kills a Hollow within 2.4 m. Uses `Math.random` today. |
| Night raid | Live walking raid (`web/night_raid.js`), every night from Day 2 plus `__rsw.forceRaidNight`. Wave `min(4, 2 + floor((day-2)/3))`. Spawn on a 26 m ring. Target = weakest intact barrier among `wall`, `gate`, closed `door`, `fence` (lowest hp, then lowest fraction, then nearest). Hit = `6 + min(3, floor((day-2)/3))` every 1.25 s. Break → walk to intact stash → steal from stash ledger: `min(3, max(1, floor(total/4)))` of the richest resource (and remove from real wallet/haul when carried) → leave. No break by dawn → leave at dawn. Report saved via `saveSurvivalStore({lastReport})`; dawn intro shows it. |
| Raid warning | Golden (p≥0.5) and Dusk (p≥0.75) HUD objective lines plus a sound-free red marker flash (`RAID TONIGHT`, 320 ms toggle). Warning stays off while raiders leave after dawn. |
| Legacy resolver | `resolveRaidNight` and `stealFromWallet` still exist in `game.js` as fallback/probes. `runRaidNow` forces the abstract path. Do not delete the probe names; keep them working. |
| Saves | `rsw.base.v1`, `rsw.base.claim.v1`, `rsw.base.sites.v1`, `rsw.base.gates.v1`, `rsw.base.stash.v1`, `rsw.inventory.v1` (`{version:1, wood, cloth, metal}`), `rsw.survival.v1` (`{version:1, day, emptied:[nodeIndex], lastReport, objIndex}`). Free Skate/photo keys (`rsw.best`, `rsw.rider`, `rsw.challenges`, `rsw.photo.v1`) are separate. |
| Tests | `python3 -m pytest -q` covers world/data Python (54 passed, 1 skipped at last run). No JS test suite; browser probes and `node --check` are used for modules. |

### 1.2 Decisions taken in this contract

- **Tiers become 5, same numeric level:** 1 Lash, 2 Timber, 3 Block, 4 Sheet, 5 Plate. Old tier numbers 1–3 stay valid. Old names Camp / Scrap Metal / Painted Steel retire from UI labels.
- **Cap becomes 400 pieces per site.** Compact v2 save keeps 400 pieces small. Existing 64-cap data migrates with no loss.
- **Canonical stock IDs:** resources are `wood`, `metal`, `cloth`, `parts`, `food`, `water`, `fuel`, `junk`, `chits`. Legacy aliases `scrap→metal` and `meds→cloth` are migration inputs only; new modules never emit them.
- **Raid baseline stays live.** SIEGE extends the walking raid and the legacy probe path. It does not replace the walking raid with the old abstract resolver.
- **Loot places replace the 10-node route.** LOOT-DIRECTOR owns the new typed-place model, 4 rarity tiers and seeded rolls. `planRouteNodes` stays exported for compatibility.
- **All survival state moves to one versioned profile** `rsw.survival.v2`, with one-way migration from the current keys. Legacy keys are left intact for rollback.

---

## 2. Fences (all workers, no exceptions)

1. **No models or Blender.** Do not edit or add `models/`, `assets/`, `scripts/build_in_blender.py`, `src/rogersville_world/`, `*.blend`, `*.glb`, `scripts/export_web_town.py`, or any Blender script. Never launch Blender. Do not add or change GLB paths or `MODEL_IDS`.
2. **Protected world files.** Never edit `data/world/`, `data/sources.json`, `town.json`, `web/ground.bin`, `web/ground.json`, `web/blender_buildings.json`, `CREDITS.md`, `web/credits.js`, or `sw.js`. No new fiction outside `data/game/` and `web/` (plus own tests/tools).
3. **No real brands or restricted media.** No Google/Bing/Apple/Esri imagery, no real brand logos or names, no ripped assets, no downloaded audio. Business names and marks must follow `AGENTS.md`. Public place names are allowed. Synth audio only.
4. **Free Skate and the 2:00 run stay untouched.** Do not change `RUN_SECONDS`, timed-run flow, scoring, tricks, physics, free-skate UI, photo mode or their storage. New code must no-op when `!state.survival` or `state.timed`. No HUD change outside survival.
5. **Seeded PRNG only.** New gameplay code must not call `Math.random()`. Use `web/prng.js` streams passed in or derived from the save `seed`. Existing `Math.random()` in `web/scavenge.js` and `createSwarm` in `game.js` must be gone from the new paths (LOOT-DIRECTOR owns scavenge; Lead owns game.js). Same seed + same inputs = same result.
6. **Versioned saves with migration.** Only `rsw.survival.v2` is written for survival state. Every load validates, clamps and migrates v1 keys. Corrupt data never breaks load. Unknown versions never overwrite the file silently.
7. **Every error on the HUD.** Module results include `{ok:false, reason:'kebab-case', message:'short HUD text'}`. Emit `error:hud` or return the error to the Lead. No console-only errors. Audio failure is silent and optional; gameplay/data/storage failure is visible on HUD.
8. **Phone-first.** Tap targets ≥44 px. One tap per action. No hold, no long press, no drag-to-delete, no deep menus. Build/loot/repair flows must stay usable at 390×844.
9. **Performance budget for the whole swarm.** Added cost across all workers: ≤100 draw calls and ≤120k triangles. Phone target: <350 draw calls, <500k triangles. Merge or instance repeated meshes. Do not add per-frame geometry rebuilds. Each worker reports measured or estimated added draw calls/triangles.
10. **No new libraries or network calls.** Vanilla ES modules and vendored `web/three.module.js` only. Node built-ins are allowed for headless sims/tests. No CDN, npm package, or external fetch.
11. **No file collisions.** Do not edit a file owned by another worker. If a needed change is in another owner's file, report the exact change to the Lead in your report; the Lead makes it.
12. **UI ownership.** DOM/CSS is allowed only in files that own UI (`web/base_build.js`, `web/survival_hud.js`, `web/build_feel.js`, `web/risk_map_ui.js`). Inject your own style tag; do not edit `index.html`. Prefix new IDs/classes so they cannot collide.

---

## 3. Shared IDs and vocabularies

`web/ids.js` (Lead-owned) exports frozen objects/arrays for the names below. Workers import from it. Do not redefine a shared ID locally.

### 3.1 Resources (stackable units in `wallet`, `haul` and `stash`)

| ID | Label | Notes |
|---|---|---|
| `wood` | Wood | Build resource. Existing. |
| `metal` | Metal | Build resource. Legacy alias `scrap` → `metal`. Existing. |
| `cloth` | Cloth | Build resource. Legacy alias `meds` → `cloth`. Existing. |
| `parts` | Parts | Rare build/repair resource. Existing stash/haul key. |
| `food` | Food | Need/upkeep resource. Existing haul key. |
| `water` | Water | Need/upkeep resource. Existing haul key. |
| `fuel` | Fuel | Vehicle tank/haul resource. Existing haul key; not in old v1 wallet. |
| `junk` | Junk | New salvage resource from LOOT-DIRECTOR; ECONOMY-QA converts/learns from it. |
| `chits` | Chits | New currency from ECONOMY-QA. |

Rules:
- `RESOURCE_IDS` is exactly those 9 IDs in that order.
- Resource counts are non-negative integers. Clamp with `Math.max(0, Math.round(Number(v) || 0))`.
- Legacy input aliases: `scrap→metal`, `meds→cloth`. Aliases are accepted only in migration and old save loaders. New loot tables, recipes, events and saves use canonical IDs.
- `stash` stores at least `wood, metal, cloth, parts, food, water, fuel, junk, chits`. Existing v1 stash values for the first 6 migrate; missing keys become 0.

### 3.2 Tiers, rarity, piece IDs and recipes

| Vocabulary | Frozen values |
|---|---|
| Piece tiers | `1 Lash`, `2 Timber`, `3 Block`, `4 Sheet`, `5 Plate` (`TIER_IDS = [1,2,3,4,5]`; `TIER_NAMES = {1:'Lash',2:'Timber',3:'Block',4:'Sheet',5:'Plate'}`). HP multipliers `[1, 1.5, 2, 2.5, 3]`. Numeric tier 1–3 from v1 saves stays as-is. |
| Rarity | `RARITY_ORDER = ['common','uncommon','rare','legendary']`; labels `Common`, `Uncommon`, `Rare`, `Legendary`. Visible odds must match the table used for the roll. |
| Current piece types | `floor`, `wall`, `door`, `roof`, `campfire`, `bedroll`, `stash`, `fence`, `gate`, `workbench`, `water_collector`, `garden_plot`. Stable snake_case IDs; never renamed or reused. |
| New piece types | STRUCTURE may add lowercase `snake_case` IDs in `data/game/base_pieces.json` and announces the final list to the Lead. Each record carries `type`, `label`, `w`, `d`, `h`, `cost`, `hp`, `tier` (minimum tier) and tags as needed. |
| Recipe IDs | Existing: `bandage` (tier 1), `field_repair` (tier 2), `harden` (tier 3). New IDs are lowercase `snake_case` in `data/game/recipes.json`, owned by ECONOMY-QA. Each workbench tier 1–5 unlocks at least one recipe. |
| Consumable item ID | `bandage` (heal 25). Kept as a stable item/recipe name. |
| Key IDs | `key_<poiId>` for each POI ID below (for example `key_ledger`). Held keys are stored as POI IDs in the risk slice or as `key_<poiId>` items; pick one representation per module and document it in the module header. |
| Site IDs | Existing 8: `us72-strip-placeholder`, `survey-downtown-edge`, `survey-us72-strip-east`, `survey-us72-strip-west`, `survey-turner-lindsey`, `survey-leemid`, `survey-wheeler-lake-shore`, `survey-north-terminus`. Wild sites use `wild-<roundedX>-<roundedY>`; same coordinates give the same ID. |

### 3.3 POI IDs (stable, 15, owned by RISK-MAP)

`ledger`, `vault`, `archive`, `gym`, `diamond`, `first_light`, `strip`, `redrock`, `lockers`, `broken_span`, `north_gate`, `long_mile`, `orchard`, `shallows`, `stones`.

Display names, coordinates, risk, hazards, locks and faction hooks live in `data/game/pois.json`. No real business marks. No guns. Combat scope is traps + melee only.

### 3.4 Loot place IDs

Stable string pattern: `<kind>:<short-hash>` where kind is one of `container`, `house`, `store`, `shed`, `wreck`. The hash is derived from the rounded coordinates `(x, y)` to 0.1 m and kind, so the same spot keeps the same ID across reloads and data order changes. Place IDs are never reused.

### 3.5 Event names

All modules emit plain objects through an injected `onEvent(type, payload)` callback (or return them). Envelope: `{ type, ...payload }`, with optional `at` seconds. The Lead dispatches to other modules and the HUD. Only names below are valid; ask the Lead before adding one.

| Domain | Events |
|---|---|
| Base/STRUCTURE | `base:claimed`, `base:site-changed`, `piece:placed`, `piece:removed`, `piece:selected`, `piece:upgraded`, `piece:repaired`, `piece:damaged`, `piece:destroyed` |
| Build/BUILD-FEEL | `build:enter`, `build:exit`, `build:invalid`, `build:repair-all`, `goal:changed`, `feedback:cue`, `onboarding:step` |
| Loot/LOOT-DIRECTOR | `loot:search-start`, `loot:searched`, `loot:found`, `loot:jackpot`, `loot:broadcast-drop`, `loot:refill`, `key:found` |
| Siege/SIEGE | `raid:forecast`, `raid:warn`, `raid:start`, `raid:hit`, `raid:breached`, `raid:stolen`, `raid:end`, `raid:report`, `hollow:alert`, `trap:triggered`, `heat:changed`, `decay:applied` |
| Risk/RISK-MAP | `poi:discovered`, `poi:entered`, `poi:cleared`, `hazard:hit`, `key:used`, `route:set`, `beacon:progress`, `faction:changed` |
| Economy/ECONOMY-QA | `resource:gained`, `resource:spent`, `recipe:learned`, `economy:crafted`, `salvage:done`, `chits:changed` |
| System/Lead | `error:hud`, `save:migrated`, `save:failed` |

Required payload fields (other fields allowed):

| Event | Required fields |
|---|---|
| `piece:placed`, `piece:removed` | `index`, `type`, `cell:[x,y]`, `rot`, `tier`, `hp` |
| `piece:upgraded` | `index`, `type`, `fromTier`, `tier`, `hp`, `maxHp` |
| `piece:repaired` | `index`, `type`, `hp`, `maxHp`, `cost:{resource:n}` |
| `piece:damaged`, `piece:destroyed` | `index`, `type`, `amount`, `hp`, `maxHp`, `tier`, `destroyed` |
| `build:invalid` | `reason`, `message`, `type` |
| `goal:changed` | `id`, `text` (≤70 chars), `seconds` |
| `feedback:cue` | `cue`, `target?` |
| `loot:found` | `placeId`, `rarity`, `bundle:{resource:n}`, `label`, `jackpot` |
| `loot:search-start` | `placeId`, `seconds` |
| `key:found` | `keyId`, `poiId` |
| `raid:warn` | `phase:'golden'\|'dusk'`, `day`, `wave`, `line` |
| `raid:start` | `day`, `wave`, `kind`, `targetIndex?` |
| `raid:hit` | `day`, `index`, `type`, `amount`, `hp`, `maxHp`, `destroyed` |
| `raid:breached` | `day`, `index?`, `type?` |
| `raid:stolen` | `day`, `res`, `amount` |
| `raid:report` | `report` (shape §5.2) |
| `poi:discovered` | `poiId`, `source` |
| `poi:entered`, `poi:cleared` | `poiId` |
| `hazard:hit` | `poiId?`, `hazardId`, `effect:{...}` |
| `key:used` | `keyId`, `poiId` |
| `beacon:progress` | `stage`, `powered`, `ending?` |
| `resource:gained`, `resource:spent` | `resource`, `amount`, `source` |
| `economy:crafted` | `recipeId`, `cost`, `result` |
| `recipe:learned` | `recipeId`, `source` |
| `salvage:done` | `consumed`, `gained`, `learned:[recipeId]` |
| `error:hud` | `message` (≤80 chars), `reason`, `source` |
| `save:migrated`, `save:failed` | `from`, `to` / `reason`, `message` |

### 3.6 Common result and feedback shapes

```js
// Every public action returns one of these.
{ ok: true, ...data }
{ ok: false, reason: 'kebab-case', message: 'Short text shown on the HUD' }

// Public error reasons use kebab-case. Add module-specific reasons in your header.
```

Lead shows every error on the HUD (toast, base status line, or intro card). UI modules may call the injected `toast(message, seconds)` directly; other modules never write DOM.

### 3.7 Coordinate and grid conventions

- Game/scene metres: `x` east, `y` north, `z` up. THREE position is `(x, up, -y)`.
- Base grid: site origin is the polygon minimum corner. `cell` is in 2 m grid units; pointer snap is half a cell (0.5 m). In save v2, piece cells are stored as quarter-cell integers: `x = Math.round(cell[0] * 4)`, `y = Math.round(cell[1] * 4)`.
- `cellCentre = origin + (cell + 0.5) * 2.0`. Rotation is `0` or `1` (90° steps).
- Screen/phone checks use viewport `390×844`.

### 3.8 Visual and audio budgets

- Flat primitives and existing models only. No new model files. If a new piece is added, use the existing merged builder with the 5-material palette or the existing GLB if one exists; do not add a new material per piece.
- BUILD-FEEL juice budget: one active flash at a time, shake ≤3 px, no blur filters on large regions, `prefers-reduced-motion` disables shake/flash animation. No post-processing. UI animation must not add draw calls.
- Audio: WebAudio synth only, optional. No files, no network.

### 3.9 Seeded PRNG API (`web/prng.js`, Lead-owned)

```js
export function hash32(...parts) -> uint32       // deterministic hash of strings/numbers
export function makeRng(seed) -> {
  next(),            // float in [0,1)
  int(maxExclusive), // integer 0..maxExclusive-1
  pick(list),        // one item
  chance(p),         // boolean
  fork(label),       // independent deterministic child stream
  state(),           // serializable stream state (number[])
  restore(state),    // load state
}
export function streamRng(seed, ...keyParts) -> makeRng(hash32(seed, ...keyParts))
```

Rules:
- New gameplay code never calls `Math.random()`.
- Prefer stateless keyed rolls where rerolling matters: loot search uses `streamRng(seed, 'loot', placeId, day, searchCount)`; raid plan uses `streamRng(seed, 'raid', day, siteId)`; salvaging uses `streamRng(seed, 'salvage', counter)`.
- If a stream advances, save its counter/state in the module's save slice. Restoring a save must not reroll a search or raid already resolved.

---

## 4. Save schema change and migration

### 4.1 Authoritative profile

- New main key: `rsw.survival.v2`. New backup key: `rsw.survival.v2.bak`. New migration marker (optional): `rsw.survival.v2.migrated`.
- Only Lead-owned `web/survival_save.js` reads/writes these keys. Workers expose `serialize()` / `load(slice)` for their slice and never touch storage.
- Free Skate / photo keys are not part of this profile and are untouched.

### 4.2 `rsw.survival.v2` shape

```json
{
  "version": 2,
  "seed": 123456789,
  "day": 1,
  "wallet": { "wood": 10, "metal": 2, "cloth": 6, "parts": 0, "food": 0, "water": 0, "fuel": 0, "junk": 0, "chits": 0 },
  "haul": { "wood": 0, "metal": 0, "cloth": 0, "parts": 0, "food": 0, "water": 0, "fuel": 0, "junk": 0 },
  "base": {
    "version": 2,
    "siteId": "us72-strip-placeholder",
    "wild": false,
    "pieces": [ { "t": "wall", "x": 12, "y": 24, "r": 0, "hp": 100, "tier": 1 } ],
    "archives": { "<siteId>": { "version": 2, "siteId": "<siteId>", "wild": false, "pieces": [] } },
    "gates": { "<siteId>": { "wall|12,24|0": true } },
    "stash": { "<siteId>": { "wood": 0, "metal": 0, "cloth": 0, "parts": 0, "food": 0, "water": 0, "fuel": 0, "junk": 0, "chits": 0 } },
    "hearth": { "siteId": "us72-strip-placeholder", "pieceIndex": 3, "tier": 1 }
  },
  "loot": {
    "version": 2,
    "searched": { "<placeId>": 2 },
    "discovered": [ "<placeId>" ],
    "pity": { "sinceRare": 0, "sinceLegendary": 0, "total": 0 },
    "tilt": {},
    "broadcast": { "day": 1, "placeId": null, "expiresDay": 1 }
  },
  "siege": {
    "version": 2,
    "heat": 0,
    "traps": { "<siteId>": [] },
    "decayDay": 1,
    "lastReport": null
  },
  "risk": {
    "version": 2,
    "discovered": [],
    "keys": [],
    "route": { "targets": [], "vehicle": "skate" },
    "beacon": { "stage": 0, "powered": false, "ending": null },
    "factions": {}
  },
  "economy": {
    "version": 2,
    "learned": [],
    "crafted": {},
    "salvaged": 0
  },
  "survival": {
    "objIndex": 0,
    "lastReport": null
  },
  "flags": {}
}
```

Field owners (Lead composes the profile; each worker owns only its slice):

| Slice | Owner | Notes |
|---|---|---|
| `seed`, `day`, `wallet`, `haul`, `flags`, `survival` | Lead | `wallet`/`haul` mutation is executed by Lead callbacks; workers read snapshots or return deltas. `survival.lastReport` keeps the existing report shape. |
| `base` | STRUCTURE | `pieces` use compact short keys `t`, `x`, `y` (quarter-cell ints), `r`, `hp`, `tier`; `hp` is rounded int `0..tierMaxHp`; `tier` 1..5. `gates` keys use `type|qX,qY|rot` in v2, where `qX = round(cell[0]*4)`, `qY = round(cell[1]*4)`; migrate v1 `type|gx,gy|rot` keys after converting piece cells to quarter ints. Stash storage helpers are owned by ECONOMY-QA; SIEGE reads/writes stash only through Lead callbacks; storage shape is fixed here. |
| `loot` | LOOT-DIRECTOR | `searched[placeId]` = day it refills (`refillDay`); alive if `day < refillDay`. `discovered` = place IDs seen. `pity`/`tilt` = bounded-roll state. `broadcast` optional current broadcast drop. |
| `siege` | SIEGE | `heat` 0..100, `traps` per site, `decayDay` last applied, `lastReport` latest raid report. Actor runtime state is not saved. |
| `risk` | RISK-MAP | `discovered` POI IDs, `keys` held key IDs (`key_<poiId>`), `route`, `beacon`, `factions`. |
| `economy` | ECONOMY-QA | `learned` recipe IDs, `crafted` counts, `salvaged` counter. Starting kit comes from wallet defaults. |
| `flags.buildFeel` | BUILD-FEEL | Onboarding seen flags only; no gameplay state. |

Rules:
- Every worker `serialize()` must return JSON-safe plain data. Unknown fields from a newer minor build are dropped safely; never crash.
- Clamp every number and enum on load. Missing fields use defaults.
- Do not store scene objects, THREE objects, DOM nodes, functions or huge logs.
- Write order: serialize whole profile → write `rsw.survival.v2.bak` with the previous good profile (if any) → write `rsw.survival.v2` → return `{ok}`. On any storage failure, keep the in-memory state, return `{ok:false, reason:'storage', message:...}` and emit `save:failed`; Lead shows it on HUD. Never claim a save succeeded when it did not.
- Save on: base change, upgrade/repair/craft, loot search, dawn/day change, raid report, risk discovery/key/beacon change, heat/trap/decay change, recipe learned, and periodic autosave. Autosave does not fire while paused? It may; keep it cheap and idempotent.

### 4.3 Migration from current keys (one-way, no data loss)

On first load with no valid `rsw.survival.v2`:

1. Read legacy keys safely with try/catch: `rsw.base.v1`, `rsw.base.sites.v1`, `rsw.base.gates.v1`, `rsw.base.stash.v1`, `rsw.base.claim.v1`, `rsw.inventory.v1`, `rsw.survival.v1`.
2. Build the v2 profile:
   - `seed`: new random uint32 from `crypto.getRandomValues` when available, else a fixed non-zero fallback derived from `Date.now()` once. Persist it; all later rolls use it.
   - `day` / `survival.objIndex` / `survival.lastReport` from `rsw.survival.v1` (sanitize with existing rules).
   - `wallet` from `rsw.inventory.v1` `{wood, cloth, metal}`; `parts/food/water/fuel/junk/chits` = 0. If no inventory key, use the live starter `{wood:10, cloth:6, metal:2}`.
   - `base`: active layout from `rsw.base.v1` converted to compact v2 pieces (`t=type`, `x=round(cell[0]*4)`, `y=round(cell[1]*4)`, `r`, `hp`, `tier` clamped 1..5; explicit `hp:0` stays 0). `siteId` from layout or `rsw.base.claim.v1` or null. `archives` from `rsw.base.sites.v1` (each converted). `gates` from `rsw.base.gates.v1`; convert old gate keys if needed and keep entries whose site exists. `stash` from `rsw.base.stash.v1` sites, pad missing 6 keys with 0, add new keys as 0. `hearth` from first campfire if present else null.
   - `loot`: fresh v2 (`places` generated on load from map, `searched:{}`, `discovered:[]`, `pity` zeros, `broadcast` empty). Old `emptied` node indices are **not** copied into typed places (old route nodes no longer exist). Keep no stale indices.
   - `economy`, `risk`, `siege`, `flags`: defaults.
3. Write v2 profile with the normal write order. Leave all legacy keys intact. Emit `save:migrated` with `{from:'v1-keys', to:2}` and show a short HUD note only if a save existed.
4. If a legacy read throws or is corrupt, skip that source, show `error:hud` (`save:failed`-style), keep other sources, and continue. Never block title/play.
5. If `rsw.survival.v2` exists but is corrupt or has an unknown version: try `rsw.survival.v2.bak`; if valid, restore it and show `error:hud`; otherwise preserve the corrupt raw in `rsw.survival.v2.bak` if empty, start fresh defaults in memory, show HUD error, and do not overwrite the user's only copy until the next explicit successful save.
6. A v1 loader must never silently overwrite a newer version.

### 4.4 Base `serialize()` contract (STRUCTURE, saves into `base`)

```js
// Export BASE_VERSION = 2; BASE_MAX_PIECES = 400.
serialize() -> { version:2, siteId, wild, pieces:[ {t, x, y, r, hp, tier} ] }
load(data)   -> accepts v2 shape or legacy v1 {version:1, siteId, pieces:[{type, cell, rot, hp, tier?}]}
migrateBaseSave(data) -> v2 shape (pure, exported)
```

- Legacy `tier` missing → 1. Explicit `hp` missing/non-finite → `tierMaxHp(rec, tier)`. `hp:0` stays rubble.
- `archives`, `gates`, `stash` stay Lead-composed around `serialize()`; `serialize()` owns only the active layout.
- `serialize()` must round-trip 400 pieces with no loss and stay compact.

---

## 5. Module APIs

Each worker owns the listed files and exports. Signatures are required; extra fields/methods are allowed if they stay backward compatible and are documented in the module header. All modules are ES modules. Pure modules must import cleanly in Node (no DOM, no THREE).

### 5.1 STRUCTURE — base tiles, edges, tiers, support, hearth, sites, collision, save

**Owns:** `web/base.js`, `web/base_tiers.js`, `web/base_house.js`, `data/game/base_pieces.json`, `data/game/base_sites.json`, and new `web/base_*.js` files except `web/base_build.js` and `web/base_storage.js`.
**May read:** Lead-owned modules for constants/types, `web/ids.js`, `web/prng.js`, `data/game/*.json` (read-only except own files).
**Must not touch:** `web/game.js`, `web/base_build.js`, `web/base_storage.js`, `web/night_raid.js`, `web/survival_hud.js`, `web/scavenge.js`, `data/world`, `assets`, `models`, `src/rogersville_world`.

**Scope:** base tiles + edges, 5 tiers (Lash/Timber/Block/Sheet/Plate), support rules, hearth claim, multi-site (8 sites + wild claim `?wild=1` flag), piece set growth, 400-piece budget, collision footprints, compact v2 save/migration, existing house kit rules.

**Exports**
- `web/base_tiers.js`:
  - `TIER_MIN=1`, `TIER_MAX=5`, `TIER_IDS=[1,2,3,4,5]`, `TIER_NAMES`, `TIER_HP_MULT`, `TIER_TINT`, `tierOf(piece)`, `tierLabel(tier)`, `tierMaxHp(recOrHp, tier)`, `upgradeCost(rec, toTier)`, `totalInvested(rec, tier)`, `refundFor(rec, tier, hp)`, `repairCostFor(rec, tier, hp)`, `tierLook(tier)`, `damageLook(hpFrac)`.
  - Existing formulas stay live for tier 1–3 unless tuning is approved by Lead; tiers 4–5 extend the same rules. Every upgrade tier costs more metal than the previous one. Refund scales by current HP and floors per resource. Repair costs at least 1 metal when damaged.
- `web/base_house.js` (after pre-split):
  - `HOUSE_TYPES`, `houseOverlapAllowed`, `validateHousePlacement`, `roofSideCount`, `createHouseKit(THREE)`.
  - House rules stay current: walls/doors on floor edges, duplicate edge refused, roof needs floor + 2 wall/door sides, removing a support with fewer than 2 sides refused, open door passable.
- `web/base.js`:
  - `createBaseSystem(opts)` with existing opts extended by `{ siteId?, wild?, onEvent?, isOpen? }`; returns existing API plus:
    - `listSites()`, `getSite()`, `selectSite(id)`, `claimSite({ siteId, wild?, playerPos? })`, `createWildSite({ x, y, heading? })` (pure site record; ID `wild-<x>-<y>`).
    - `listTypes()` returns `{type,label,w,d,h,cost,hp,tier,tags}` copies.
    - `validate`, `footprint`, `cellAt`, `tryPlace`, `tryPlaceAt`, `selectAt`, `getSelected`, `removeSelected`, `removeAt`, `removeLast`, `rotateSelected`, `rotateAt`, `setGhostType`, `setGhostWorld`, `rotateGhost`, `clearGhost`, `enter`, `exit`, `update`, `ready`.
    - `getSupport(pieceIndex)` → `{ok, floorBelow, sides, roofOk}` (for UI/validation).
    - `getHearth()` → `{siteId, pieceIndex, tier}` or null; `claimHearth(siteId, pieceIndex)`; hearth state also written by `serialize`/Lead profile.
    - `applyDamage(entries)` → `{ok, applied:[{index,type,hp,maxHp,amount,tier,destroyed}]}`; batched; clamps 0..maxHp; calls injected `persist` or `save()`; emits `piece:damaged`/`piece:destroyed`; on save failure revert and return `{ok:false, reason:'storage', message}`.
    - `repairPiece(index)` → `{ok, index, hp, maxHp, cost?, reason?}`; restores full HP; caller pays cost (pure cost helper remains exported).
    - `upgradePiece(index, toTier)` → `{ok, index, tier, hp, maxHp, cost?, reason?}`; refuses max tier and rubble; scales current HP fraction to new max; caller pays.
    - `getCollisionRects({ isOpen? })` → `[{ index, type, rect:{cx,cy,w,d}, solid }]`; rubble excluded; open door/gate excluded; existing `listPieces()` still works for Lead's collage.
    - `serialize()` / `load(data)` / `save()` / `reset()` / `migrateBaseSave(data)` with v2 shape (§4.4); accepts v1. `getDrawCalls()` reports merged sets + model clones; rubble set included.
  - `BASE_VERSION=2`, `BASE_MAX_PIECES=400`, `BASE_STORAGE_KEY` no longer used by game (Lead passes a storage adapter or syncs via save module; keep optional storage for tests).
  - Events: `base:claimed`, `base:site-changed`, `piece:placed`, `piece:removed`, `piece:selected`, `piece:upgraded`, `piece:repaired`, `piece:damaged`, `piece:destroyed`.

**Wild claim:** `createWildSite` checks a 12×16 m flat rectangle around the player point using `sampleGround`; refuse with `{ok:false, reason:'wild-unsupported'|'no-ground'|'slope'|'outside-town', message}`. Lead passes `?wild=1` and town bounds. No `data/world` writes.

**Proof to report:** place/upgrade tier 1→5 costs/HP/refund/repair math; 400-piece serialize/load round trip; v1→v2 migration preserves layout/hp/tier/rubble; site switch + archives; wild claim accept/refuse; open gate/door collision; rubble non-colliding; `node --check`; no forbidden files touched.

### 5.2 SIEGE — breach graph, Hollow vs raiders, heat, forecast, decay, traps, dawn report, actor mode

**Owns:** `web/night_raid.js`, new `web/siege.js`, optional `data/game/siege.json`.
**May read:** `web/ids.js`, `web/prng.js`, base pieces/callback shapes, `data/game/*.json` (read-only).
**Must not touch:** `web/game.js`, `web/base.js`, `web/base_build.js`, `web/base_storage.js`, `web/base_tiers.js`, `web/scavenge.js`, `data/world`, models/assets.

**Scope:** breach-cost graph; Hollow vs raider threat profiles; heat; raid forecast; decay upkeep; traps; dawn report; actor mode. Keep current walking raid behaviour and existing probe/API names. No whole-map pathfinding. Spawn near base.

**Exports — `web/siege.js` (pure)**
- Constants: `RAID_START_DAY=2`, `BASE_SPAWN_RADIUS_M=26`, `RAID_HIT_INTERVAL=1.25`, `HEAT_MAX=100`, `HEAT_DECAY_PER_DAY=5`. Keep live baseline: `raidWaveSize(day)`, `raidHitDamage(day)`, `raidInterval` unless Lead approves a tuning change from the sim.
- `createSiegeDirector(opts = {})` with injected getters/callbacks:
  - opts: `{ seed?, getDay, getPieces, footprintOf, maxHpOf, labelOf, isGateOpen, getSite, getClaimedSiteId, isForced?, applyDamage?, stealStash?, onEvent?, onBanner? }`. The director never owns resources or persistence; Lead applies wallet mutations from its returned plan.
  - `isRaidNight(day?) -> boolean` (live rule `day >= 2` or forced; no night-4 gate).
  - `waveSize(day)` and `forecast(day?) -> { raidNight, day, wave, hitDamage, interval, kind:'raiders'|'hollow'|'both', heat, nextRaidDay, weakestTarget:{index,type,hp,maxHp}|null, breachCost:{resources:{resource:n}, seconds:number}|null, lines:[string] }`. `breachCost` is the cost to break the chosen barrier from outside; it must not assume whole-map paths.
  - `breachGraph()` → `{ barriers:[{index,type,hp,maxHp,tier,open,weakest,secondsToBreak}], weakestIndex, enclosedCells?:number }`; closed gate/door blocks; open door/gate does not; rubble (`hp<=0`) excluded.
  - `hollowPlan(day?) -> { cap, spawnInterval, speed, damage, swingRange, alertRadius }`; baseline matches live swarm (cap `min(18, 3+day*2)`, interval 4.5, speed `2.6+min(1.2, day*0.12)`, damage 10, hit interval 1.2). SIEGE may add heat/noise alert radius.
  - `setHeat(value)`, `addHeat(amount)`, `heat()`; clamp 0..100; emits `heat:changed`. Lead calls `addHeat` on loud events (search noise, etc.).
  - `rolloverDay(day)` → `{ day, heat, decayed:[{index,type,amount,hp,destroyed}], lines:[string], events }`; applies heat decay and optional upkeep/decay (owned by SIEGE; must not cause total wipe or destroy pieces without a visible report). If decay is off in data, return empty decayed.
  - Traps: `trapDefs` / `listTrapDefs()` → `[{type,label,cost:{resource:n},effect,desc}]`; `canPlaceTrap({siteId, index, type, pieces})` → `{ok, reason?, message?}`; `addTrap({siteId, index, type})`, `removeTrap({siteId, index})`; `triggerTrap({siteId, actor})` → `{triggered:[{type,index,effect}], events}`. Traps live in `siege.traps`; Lead/STRUCTURE owns any trap piece rendering/placement.
  - `makeReport({day, reason, forced, damaged, stolen, lines})` and `normalizeReport(raw)`; report shape:
    ```js
    { ok:true, day, reason:'breach'|'dawn'|'nightfall'|'death'|'probe',
      forced:false,
      damaged:[{index,type,label,amount,hp,maxHp,tier,destroyed}],
      stolen:{res,amount}|null,
      lines:[string] }
    ```
    Existing `sanitizeSurvivalReport` fields must remain compatible.
  - `serialize() -> { version:2, heat, traps, decayDay, lastReport }`, `load(slice)`.
  - Events: `raid:forecast`, `raid:warn`, `raid:start`, `raid:hit`, `raid:breached`, `raid:stolen`, `raid:end`, `raid:report`, `hollow:alert`, `trap:triggered`, `heat:changed`, `decay:applied`.
- **`web/night_raid.js`**: keep `createNightRaid(opts)` and `raidWaveSize(day)` signatures and current callback names (`THREE, scene, groundHeight, getPieces, footprintOf, getSite, getClaimedSiteId, isGateOpen, maxHpOf, labelOf, applyDamage, steal, onBanner, onReport, isForced`). Extend:
  - Add `onEvent`, `plan?` / `setPlan(plan)` (from `forecast`), `mode:'raiders'|'hollow'|'both'`; `start(day, plan?)`, `update(dt)`, `atDawn()`, `clear()`, `hudLine()`, `state()`, `isActive()`, `getReport()`.
  - Keep current behaviour: wave 2–4 (unless plan says otherwise), spawn 26 m ring, walk to weakest barrier, hit every 1.25 s, break → walk to intact stash → steal once → leave; dawn → leave with report. No whole-map pathfinding.
  - `steal` callback returns `{res, amount}`; Lead/ECONOMY expose stash steal. Report must explain every destroyed piece and stolen resource.
  - Emit events through `onEvent`: `raid:start`, `raid:hit`, `raid:breached`, `raid:stolen`, `raid:end`, `raid:report`.
  - Use seeded PRNG from `opts.rng` for spawn jitter/choices if any; no `Math.random()`.
- Hollow vs raiders: Lead owns `createSwarm` in `game.js`; SIEGE supplies `hollowPlan()`/heat hooks and Lead applies them. Do not add Hollow actors in `night_raid.js` unless via the same plan/event contract.

**Proof to report:** forecast/breach graph on a closed gate, open gate, closed door, fence, rubble; wave/hit values for Day 2, 5, 8; raid start → break → steal → leave → report; dawn exit; save slice round trip; seeded determinism; existing `raidWaveSize` and `state()` fields preserved; `node --check`.

### 5.3 BUILD-FEEL — instant build mode, phone controls, upgrade/repair feel, goal strip, synth cues, onboarding, juice budget

**Owns:** `web/base_build.js` (UI controller after pre-split), `web/survival_hud.js`, new `web/build_feel.js`, new `web/build_sfx.js`, optional `data/game/onboarding.json`.
**May read:** `web/ids.js`, `web/base_tiers.js`, `web/base_house.js`, `web/base_storage.js` (read-only), DOM of the game, Lead injection callbacks.
**Must not touch:** `web/game.js`, `web/base.js`, `web/base_house.js`, `web/base_tiers.js`, `web/base_storage.js`, `index.html`, `web/scavenge.js`, `web/risk_map_ui.js`.

**Scope:** instant build mode, phone controls, upgrade/repair feel, 3-second goal strip, synth audio cues, juice budget, onboarding with no text walls. Keep all existing build UI probes and IDs working (`#bb-panel`, `#bb-action`, `#bb-repair-all`, `#bb-tiles`, `#bb-craft-row`, `#bb-upgrade`, etc.).

**Exports**
- `web/base_build.js`:
  - Keep `createBaseBuildController(opts)` and its existing API (`update(dt, nowMs)`, `open`, `close`, `refresh`, `restore`, `updateMarkers`, `setRaidWarning`, `claimLot`, `playerAtClaimedLot`, `playerLot`, `getClaimedSiteId`, `getLot`, `isOpen`, `capturesPointer`, `getState`). Add `opts.onEvent` optional; emit `build:enter`, `build:exit`, `build:invalid`, `build:repair-all`, `feedback:cue` via it or returned hooks.
  - Phone rules: all interactive controls ≥44 px, one tap, no hold/long press. Build panel fits 390×844 without overlapping the repair-all prompt. Build mode closes at night; clock still runs during build.
  - Upgrade/repair feel: show tier name, HP bar, repair cost, upgrade cost, max-tier/rubble states; show instant feedback through CSS (flash/scale), not new draw calls. Repair-all prompt stays available at the claimed marker, including at night, and shows total cost.
  - Workbench recipe row uses ECONOMY-QA's recipe data via existing callbacks; do not hardcode recipe effects in UI.
- `web/build_feel.js` (pure/DOM helper, phone-first):
  - `createGoalStrip(opts)` → `{ el, show(text, ms=3000), set(goal), update(ctx), hide(), getState() }`; one short goal line (≤70 chars), fades after ~3 s, never blocks controls, hidden outside survival/build flow. Consumes `goal:changed` or `set(ctx)`.
  - `createOnboarding(opts)` → `{ next(ctx), markSeen(id), isSeen(id), serialize(), load(data), reset() }`; short one-line hints only, no modal walls; state saved under `flags.buildFeel`.
  - `feedbackFor(event)` → `{ cue, shake, flash, toast? }` with juice caps (shake ≤3 px, one flash, no new draw calls).
  - `canPrompt(ctx)` helpers if needed; no state mutation of game state.
- `web/build_sfx.js`:
  - `CUE_NAMES` (e.g., `build-place`, `build-remove`, `build-select`, `build-error`, `build-upgrade`, `build-repair`, `build-gate`, `goal-pop`, `raid-warn`); `createBuildSfx(opts)` where opts `{ getContext?, getMaster? }`; returns `{ play(name, opts?), setEnabled(bool), names }`. Synth only, optional, no files, no network; no-op safely when audio is unavailable or muted. Lead can route to existing `sound()` instead if wiring is simpler; do not edit game.js.
- `web/survival_hud.js`:
  - Keep all existing methods (`show`, `hide`, `isVisible`, `setDay`, `setClockText`, `setPhase`, `setNeeds`, `setHaul`, `setObjective`, `prompt`, `toast`, `intro`, `destroy`). Add `setGoal(goal|null)` / `setRaidLine(text|null)` if useful for goal strip/raid line; do not remove existing DOM IDs or classes used by probes. HUD additions must be phone-safe and not overlap at 390×844.
  - Error contract: `toast()` and `intro()` remain the visible surface; Lead routes module errors to them.

**Proof to report:** build panel/repair-all/recipe/upgrade/repair layout at 390×844 with rect checks (no overlap, buttons ≥44 px); marker warning flash still works; goal strip shows and fades in 3 s; onboarding hints use short lines; cues synth without console errors and no-op when audio is missing; existing `getState()` probes intact; no new draw calls; `node --check`.

### 5.4 LOOT-DIRECTOR — typed containers, tables, seeded rolls, pity/tilt, jackpots, 4 rarity tiers, flow, roof/grind loot, broadcasts, keys, junk

**Owns:** `web/scavenge.js`, `web/loot_places.js`, new `web/loot_director.js`, new `data/game/loot_tables.json` (and optional `data/game/loot_places.json` only if generated data is needed; runtime IDs must stay stable).
**May read:** `web/ids.js`, `web/prng.js`, `town` data passed as arguments (buildings, roads, cars, bounds), base sites for proximity, `data/game/*.json` read-only.
**Must not touch:** `web/game.js`, `web/base*.js`, `web/survival_hud.js`, `web/night_raid.js`, `web/risk_map*.js`, `data/world`, models/assets.

**Scope:** replace the 10-node route in the game with fixed typed places (max 60, ≥6 within 200 m of every base site using seeded roadside/yards fallback for empty lots), tables from real business/building types (original game names, no real brands), seeded rolls, pity + bounded needs tilt, jackpot events, 4 rarity tiers with visible odds, flow speeds search, roof/grind loot access, broadcast drops, keys, junk salvage. One tap, 0.4 s base ring, no hold.

**Exports — `web/loot_director.js` (pure, Node-importable)**
- `RARITY_ORDER`, `RARITY_LABEL`, `PLACE_TYPES = ['container','house','store','shed','wreck']`, `ACCESS = ['ground','roof']`.
- `visibleOdds(placeOrOdds)` → `[{rarity, pct}]`; percentages sum to 100 and match the table used by `search`.
- `searchSecondsFor(flow)` → `Math.max(0.22, 0.4 / (1 + 0.1 * (clamp(flow,1,8) - 1)))`.
- `planLootPlaces({ buildings, roads, cars, water, bounds, baseSites, seed, groundHeight?, max=60 })` → `place[]`:
  ```js
  { id, kind, x, y, access:'ground'|'roof', buildingIndex? , risk:1..3,
    noiseRadius:number, respawn:'dawn'|3, locked?:{keyId}|null, odds?:{...} }
  ```
  Rules: stable IDs `kind:hash`, ≤60 total, ≥6 within 200 m of every site in `baseSites`, ≥35 m spacing, no building footprint/road/water/steep overlap, deterministic from `seed` (no `Math.random`). Fallback roadside caches may be added near sparse lots.
- `bundleLabel(bundle)` using canonical resource IDs.
- `createLootDirector({ seed, places, tables, day? })`:
  - `listPlaces()`, `getPlace(id)`, `promptFor(id)` → `{ ok, placeId, label, kind, odds, noiseRadius, access, locked, message? }`.
  - `search(placeId, ctx)` where ctx `{ day, flow?, needs?, wallet?, entity? }` → `{ ok, reason?, found:{ placeId, rarity, bundle, label, odds, jackpot, key?, broadcast? }, refillDay, events }`; rejects empty/not-ready/locked; uses keyed seeded PRNG; updates pity/tilt; visible odds match outcome table; bounded needs tilt (cap the shift; document exact cap in `data/game/loot_tables.json`) and pity (document thresholds; never guaranteed in a way that breaks odds display? Show adjusted odds in `promptFor`).
  - `onDawn(day)` → `{ refilled:[placeIds], events }`: container/wreck daily, house/store/shed after 3 dawns; old `searched[placeId]` refill day; no refill on quit/reload/death same day.
  - `currentBroadcast(day)`, `startBroadcast(day, placeId?)`, `claimBroadcast(placeId, day)`; save state in `loot.broadcast`.
  - `grantKey` not here: key drops emit `key:found`; Lead passes to RISK-MAP.
  - `serialize()` → `{ version:2, searched, discovered, pity, tilt, broadcast }`; `load(slice)` validates/clamps; `resetDay(day)`.
  - Events: `loot:searched`, `loot:found`, `loot:jackpot`, `loot:broadcast-drop`, `loot:refill`, `key:found`.
- `web/loot_places.js`: keep pure functions and names used elsewhere (`PLACE_RARITY`, `RARITY_ORDER`, `rollLoot(kind, rng, place)`, `bundleLabel`, road clearance helpers). Update `RARITY_ORDER` to 4 tiers; `rollLoot` must take/use a seeded `rng` and return canonical resource IDs; keep `filterOffRoadPlaces` / `fillOffRoadPlaces` working. Fix the misleading "Sorted rarest-first" comment.
- `web/scavenge.js`: keep `LOOT_KINDS` and `planRouteNodes` exports for compatibility; `createScavenge(opts)` keeps existing API (`group, update, refreshGround, nodes, promptText, nearby, interactNow, consume, tap, cancelTap, isSearching, searchSeconds, takeFound, inventory, haulWeight, serialize, load, reset, drawCalls`) and existing one-tap ring/beacon look. Add opts `{ places, director, rng?, getFlow?, canReach?, onEvent?, models? }`:
  - When `director` is supplied, search completion calls `director.search(placeId, ctx)` and adds `found.bundle` into haul using canonical IDs; `tap()` starts the 0.4 s ring; completion auto-runs without holding.
  - `places()` returns copies with `empty`/`refillDay`; `nodes()` remains for legacy tests.
  - Roof/grind places: `access:'roof'` places draw at roof height (or use injected `canReach(place, player)` callback) and only complete when reachable; surface lift still works.
  - No `Math.random()` anywhere in the runtime; use director/rng keyed streams. `serialize()` may stay v1 for the haul/empty module state during migration; the Lead's profile stores `director.serialize()` in `loot` and haul in `haul`.
  - Draw calls: keep ≤ existing budget; new place visuals must batch/instance (report count).
- Keys: key drops in `found.key` use `key_<poiId>`; emit `key:found` with `{keyId, poiId}`. Do not write `risk` state.

**Proof to report:** place plan for 8 sites gives ≥6 within 200 m each, ≤60 total, spacing/no-overlap, stable IDs on two runs; odds sum 100 and visible odds match 200 seeded rolls; refill rules (daily vs 3-dawn); pity/tilt never out of bounds; flow search times; one-tap completion and roof access; keys/junk/jackpot/broadcast events; no `Math.random` in owned files; `node --check`.

### 5.5 RISK-MAP — 15 POIs, risk tiers, hazards, locks/keys, discovery, vehicle rings, route planner, factions, Beacon

**Owns:** new `web/risk_map.js`, optional new `web/risk_map_ui.js`, new `data/game/pois.json`.
**May read:** `web/ids.js`, `web/prng.js`, Lead callback data (day, player, vehicle, keys, wallet, discovered). May read existing town/road data passed by Lead; never edit `data/world`.
**Must not touch:** `web/game.js`, base/build/loot/siege files, `data/world`, `assets`, `models`, `src/rogersville_world`, `index.html`, `web/survival_hud.js`.

**Scope:** 15 POIs with stable IDs §3.3, risk tiers 1–5, hazards, locks/keys, discovery, vehicle rings, route planner, faction hooks, Beacon endgame. Combat remains traps + melee, no guns. Goals: give the player reasons to leave the starting strip, choose risk, plan a route, unlock POIs, and power the Beacon.

**Data — `data/game/pois.json`**
```json
{ "version": 1, "pois": [
  { "id": "ledger", "name": "The Ledger", "kind": "town_hall",
    "x": 0, "y": 0, "radius": 25, "risk": 1,
    "hazards": [ { "id": "h1", "type": "fire", "radius": 8, "severity": 1 } ],
    "lock": { "type": "none", "keyId": null, "vehicle": null },
    "lootTags": ["house", "store"], "faction": "remnant",
    "beacon": true }
] }
```
- Exactly 15 POIs with the IDs in §3.3. All 15 present in data; missing optional fields default safely.
- Coordinates are gameplay fiction in `data/game/`, derived from existing map data; no Google imagery, no new world data. Names may use public place names; original names for businesses/factions.
- `risk` integer 1..5. `hazards` have stable `id`, `type` in a documented list, `radius`, `severity`. Locks: `{type:'none'|'key'|'vehicle', keyId?:'key_<poiId>'|null, vehicle?:'skate'|'bike'|'car'|...|null}`.

**Exports — `web/risk_map.js`**
- `POI_IDS` (from `web/ids.js`), `POI_RISK_LABELS`, `VEHICLE_RINGS` (reach metres per vehicle type; document source/tuning), `normalizePois(data)`.
- `createRiskMap({ data, seed?, onEvent? })`:
  - `list()`, `get(id)`, `nearest(x, y, filter?)`, `inRadius(x, y, radius)`, `visibleOnMap()`.
  - `discover(id, source?)` → `{ok, poiId, newlyDiscovered}`; `discoverNear(x, y, radius, source?)` → `{discovered:[poiIds]}`; `isDiscovered(id)`; emits `poi:discovered`.
  - `visit(id, ctx?)` → `{ok, reason?, message?}`; checks discovery/lock; emits `poi:entered`/`hazard:hit`; `clear(id)` emits `poi:cleared`.
  - `checkAccess(id, { keys, vehicle, discovered })` → `{ok:true}` or `{ok:false, reason:'locked-key'|'locked-vehicle'|'undiscovered', message, lock}`.
  - `keyIdFor(poiId)` → `key_<poiId>`; `grantKey(keyId, source?)`, `hasKey(keyId, keys?)`, `useKey(keyId)` (returns `{ok, keyId, poiId}`, emits `key:used`); keys stored under `risk.keys`. Loot emits `key:found`; Lead forwards to `grantKey` or risk map exposes `grantKey`.
  - `reachFor(vehicleType)`, `poisInRing(vehicleType, from?)`, `ringFor(poi, vehicleType)` → whether reachable within the vehicle ring.
  - `planRoute({ from:{x,y}, targets:[poiIds], vehicle, keys, day? })` → `{ ok, legs:[{ from:{x,y}, to:{x,y}, poiId, distanceM, risk, warnings:[string] }], totalM, estSeconds, warnings }`. Lightweight route ordering, not whole-map pathfinding; validates locks/risk warnings. `setRoute(config)`/`getRoute()` persists `risk.route`, emits `route:set`.
  - `hazardsAt(x, y, ctx?)` → hazard list; `resolveHazard(hazardId, ctx)` → `{ok, hazardId, effects:{health?:number, items?:{...}, events}, message}`; Lead applies health/items; emits `hazard:hit`.
  - `factionStanding(faction)`, `adjustFaction(faction, delta)`; range clamp documented; emits `faction:changed`.
  - Beacon: `beaconState()` → `{stage, powered, ending, requirements:[{id,label,ok}]}`; `advanceBeacon(stageId, ctx)` / `powerBeacon(ctx)` → `{ok, stage, powered, ending?:'signal'|'homestead', missing?:[string], message}`; emits `beacon:progress`. Requirements use existing resources/POIs/keys; no new item IDs outside §3.
  - `serialize()` → `{ version:2, discovered, keys, route, beacon, factions }`; `load(slice)` clamps.
  - Events: `poi:discovered`, `poi:entered`, `poi:cleared`, `hazard:hit`, `key:used`, `route:set`, `beacon:progress`, `faction:changed`.
- `web/risk_map_ui.js` (optional but preferred):
  - `createRiskMapUi({ map, mount?, onEvent?, onClose? })` → `{ show(), hide(), toggle(), update(ctx), isOpen(), el }`.
  - Phone-first overlay: ≥44 px targets, one tap to select a POI/set route, short lines, no deep menus. Self-contained CSS prefix `rm-`; inject style; do not edit `index.html` or `survival_hud.js`. It must not block movement/build controls when hidden.
  - Show POI name, risk tier, lock/key hint, discovery state, hazards, route summary and Beacon progress. Errors via injected `toast` or `onEvent('error:hud')`.

**Proof to report:** all 15 IDs valid and unique; load missing/bad fields defaults; discover/visit/lock/key flows; vehicle ring boundary checks; route plan for 3 POIs with locks/risks; hazard and faction state; Beacon progress to an ending; UI at 390×844 with ≥44 px buttons if UI is in scope; save slice round trip; `node --check`.

### 5.6 ECONOMY-QA — items/recipes, workbench tiers, learn-by-scrapping, salvage, chits, progression, anti-degenerate guards, headless sim, data tests

**Owns:** `web/base_storage.js`, new `web/economy.js`, new `data/game/recipes.json` (if data-driven), new `tools/economy_sim.mjs`, new `tests/test_economy_data.py`.
**May read:** `web/ids.js`, `web/prng.js`, `web/base_tiers.js`, all `data/game/*.json` read-only for validation/sim.
**Must not touch:** `web/game.js`, `web/base.js`, `web/base_build.js`, `web/scavenge.js`, `web/night_raid.js`, `web/risk_map.js`, `web/siege.js`, `data/world`, models/assets.

**Scope:** items/recipes, workbench tiers 1–5, learn-by-scrapping, salvage, chits, progression, anti-degenerate guards, headless Node sim (6 archetypes × 30 days), fun-metric report, data tests. Keep existing `web/base_storage.js` exports used by `game.js` working (`STASH_RES_KEYS`, `WORKBENCH_RECIPES`, `recipesForTier`, `recipeById`, `normalizeStash`, `readStashStore`, `writeStashStore`, `stashForSite`, `setStashForSite`, `highestStashKey`, `STASH_KEY`). Stash shape uses canonical resource IDs from §3.1; storage version 2 shape written by Lead profile (keep legacy store helper compat if needed).

**Exports — `web/economy.js` (pure, Node-importable)**
- `RESOURCE_IDS` re-export from `web/ids.js`; `CHIT_VALUE` (chits per resource), `WORKBENCH_TIERS` (1..5), `RECIPES` normalized from `data/game/recipes.json` / embedded fallback.
- Recipe record shape:
  ```js
  { id:'bandage', name:'Bandage', tier:1, cost:{cloth:2}, effect:'heal', amount:25,
    desc:'Heal 25 health', repeatable:true, learnedBy:'start'|'craft'|'salvage' }
  ```
  - Existing IDs stay: `bandage` (tier 1), `field_repair` (tier 2), `harden` (tier 3). At least one recipe per workbench tier 1..5.
  - Cost keys only canonical resources; all amounts positive integers; no recipe may produce more resource value than it consumes (anti-degenerate).
- `workbenchTier(pieces, tierOf?)` → highest tier among intact (`hp>0`) workbench pieces, 0 if none.
- `recipesForTier(tier)` / `availableRecipes({ workbenchTier, learned, wallet })`; locked recipes appear with `locked:true` and a short reason, never deep menu.
- `createEconomy({ recipes?, seed? } = {})` or equivalent exported functions:
  - `canCraft(recipeId, ctx)` → `{ok, reason?, message?, cost}`; ctx `{wallet, pieces, health, workbenchTier, learned}`; refuses unknown/locked/tier/max health/no damaged pieces/full tier/no barrier/missing resources with short messages.
  - `craft(recipeId, ctx)` → `{ok, recipeId, cost, walletDelta, pieceOps?, healthDelta?, result:{...}, events}`; pure. Effects: `heal` adds health up to 100; `repair` adds HP to damaged pieces (field_repair +30 HP to all damaged, cap maxHp); `upgrade`/`harden` raises weakest eligible barrier tier by 1; any new effects documented in `recipes.json` and handled via returned ops Lead can apply through STRUCTURE/SIEGE APIs. No mutation of ctx; Lead applies and saves.
  - `salvage(ctx)` / `scrapJunk({ junk, wallet?, learned, rng })` → `{ok, consumed:{junk:n}, gained:{resource:n}, learned:[recipeId], message, events}`; learn-by-scrapping uses seeded rng, bounded to at most one new recipe per call and only from a documented learn pool; junk value never exceeds inputs; emits `salvage:done`/`recipe:learned`.
  - `sellPrice(resource)` / `sellToChits({ wallet, resource, amount })` → `{ok, cost, gain:{chits}, message?}`; `buy` optional; emits `chits:changed`.
  - `progression(state)` → metrics: `{ day, recipesKnown, recipesTotal, workbenchTier, baseTier?, chits, crafted, salvaged, survivedRaids, walletValue }`.
  - `auditState(state)` → `{ ok, violations:[string] }`: flags negative counts, non-finite, unknown IDs, net-positive recipe loop, refund+repair arbitrage if detectable from slice, over-cap counts. Used by tests/sim.
  - `serialize()` → `{ version:2, learned, crafted, salvaged }`; `load(slice)` clamps/dedupes IDs.
  - Events: `resource:gained`, `resource:spent`, `recipe:learned`, `economy:crafted`, `salvage:done`, `chits:changed`.
- `web/base_storage.js`: keep current stash + recipe API names; recipes re-export from `web/economy.js`/`recipes.json` so UI and Lead have one source. `STASH_KEY` legacy helpers remain for migration; new profile path handled by Lead.
- **Headless sim** `tools/economy_sim.mjs`:
  - `node tools/economy_sim.mjs [--days 30] [--json]`; imports pure modules/data only (no DOM/THREE); uses `web/prng.js`.
  - Runs 6 archetypes for 30 days: `builder`, `hoarder`, `scavenger`, `raider`, `trader`, `minimalist`. Each day: loot/search model, build/upgrade/repair, raid/steal/repair sink, salvage/learn, chits; output per-archetype summary + fun metrics (resources gained/spent, repairs, raids survived, recipes learned, workbench tier, chits, max wallet, ending state) and hard invariant checks.
  - Exit 0 and `"pass": true` only when all 6 finish 30 days, no negative/NaN/unknown ID state, no unbounded positive loop, and all recipe/odds data invariants pass; otherwise exit 1 with a short failure list.
- **Data tests** `tests/test_economy_data.py` (pytest, no Node needed):
  - Validate `data/game/recipes.json`, `data/game/loot_tables.json`, `data/game/pois.json`, `data/game/base_pieces.json`: unique IDs, canonical resource keys, positive costs, tiers 1..5 have at least one recipe, 4 rarity tiers with odds summing to 1.0, 15 POIs with unique valid IDs, each POI risk 1..5 and valid lock/hazard shape, piece records valid dims/cost/hp.
  - Guard no forbidden paths/IDs (no `src/rogersville_world`, `data/world`, `.glb`, `.blend`, real brand fields).
  - Fail with a short pytest message naming the record; tolerate optional files only if the contract marks them optional (loot tables/pois required at integration).

**Proof to report:** recipe unit checks for existing 3 + new tiers; learn-by-scrapping bounds; salvage/chits invariants; audit violations; `node tools/economy_sim.mjs --days 30 --json` pass and metrics; `python3 -m pytest -q tests/test_economy_data.py`; `node --check`; no `Math.random` in owned files.

---

## 6. Lead integration contract

- **Lead owns:** `web/game.js`, `index.html`, `.github/workflows/pages.yml`, `web/ids.js`, `web/prng.js`, `web/survival_save.js`, `docs/SWARM_CONTRACTS.md`, `docs/DECISIONS.md` (decision log), unlisted existing files, all git actions, final browser verification and deployment check.
- **No worker edits `game.js`.** If a worker needs wiring, it exports the API/events/callbacks above and lists the needed call sites in its report.
- **Event flow:** Lead creates small `emit(type, payload)` callbacks for each module, records `error:hud` and shows the message on the survival HUD (toast or intro), and passes events to BUILD-FEEL goal strip/audio and other modules as needed. Do not let two modules mutate the same state: STRUCTURE mutates pieces; Lead mutates `wallet`/`haul` and saves; LOOT-DIRECTOR decides loot; SIEGE decides raid plans/heat/traps; RISK-MAP decides POI/discovery/keys/beacon; ECONOMY-QA decides recipes/costs. The Lead executes the mutation after `{ok:true}` and commits it to the profile.
- **Save authority:** Lead's `web/survival_save.js` loads/migrates once, passes slices to modules via `load(slice)`, composes `serialize()` slices into `rsw.survival.v2`, and writes backup then main. Workers never write localStorage. `saveSurvivalStore`/legacy helpers in `game.js` are updated by Lead to write the profile (legacy keys read-only).
- **Survival-only guards:** Lead wraps every new module call behind `state.survival && !state.timed` or the survival build/marker path. Free Skate and the 2:00 run must remain identical. Existing probe names (`window.__rsw.*`, `runRaidNow`, `resolveRaidNight`, `game`, `base`, `baseBuild`, `nightRaid`, etc.) must keep working; new probes can be added.
- **Legacy compatibility:** Keep `resolveRaidNight`, `stealFromWallet`, `raidWaveSize`, `createNightRaid`, `createScavenge`, `createBaseBuildController`, `createBaseSystem`, and `web/base_storage.js` exports and probe names alive. Do not delete existing UI IDs/classes used by probes. Old saves migrate once.
- **Merge order at fan-out:** (1) STRUCTURE + ECONOMY-QA create shared data/API base; (2) LOOT-DIRECTOR + SIEGE + RISK-MAP + BUILD-FEEL in parallel on their own files; (3) Lead wires `game.js`, `web/survival_save.js`, `web/ids.js`, `web/prng.js`, updates pages staging only if needed (currently `cp data/game/*.json` covers new JSON), runs integration and phone checks.
- **Phone/performance gate:** At 390×844, all touch controls ≥44 px and no overlap; measure or confirm draw calls/triangles within budget; zero console errors; every failure visible on HUD. Existing Slice 1/2 flows still pass: claim/place/upgrade/repair/repair-all/craft/stash/raid warning/walking raid/steal/dawn report/free skate/timed run.

## 7. Definition of done for worker reports

Report in this shape, short:
- **PASS / ISSUES / BLOCKED**
- Files changed (only owned files; confirm no forbidden paths).
- Exact commands run and result (`node --check`, pytest, sim, headless/browser probe).
- What was measured (draw calls/tris if changed, phone rects, seeded determinism).
- What was not checked.
- Cross-file changes needed from the Lead (exact file/function).

A worker is not done if it edits another owner's file, adds a new storage key, uses `Math.random()` in new gameplay, misses an HUD error path, or leaves saves unversioned/unmigrated.

---

## 8. Recon appendix: stale doc lines (living design/API docs)

These are contradictions found against the live code above. `docs/coverage/*` files are dated 2026-12-14 evidence snapshots; they contain many more stale line refs (abstract raid, night-4 cadence, 1.2 s search, full refund, etc.) and are not living contracts. The main living docs need these corrections or a "superseded by SWARM_CONTRACTS" banner.

| Doc | Stale lines | Now wrong because |
|---|---|---|
| `docs/LOOT_AND_BASE_DESIGN.md` | 24, 37, 248–249, 275 | Says raids are nights 4/7/10, strength `min(7, 3+floor((day-4)/2))`, and a night-4 hit of 45. Live: walking raid every night from Day 2, wave 2–4, hit 6–9 every 1.25 s. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 29–31 | Says the first sealed cell costs 13 wood + 1 metal. Its own table sums to 18 wood + 1 metal (floor 2 + 3 walls 6 + door 3w1m + roof 2 + campfire 5 = 18w1m); live kit is 10w6c2m. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 36–40 | "Night 4 first raid" and "Tier 1 or 2" base progression. Live: nights start at Day 2; tiers are per-piece 1–3. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 50 | "Fuel is not in version 1 loot." Live has fuelcan nodes, haul `fuel`, and a vehicle tank. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 64–67, 106–110 | Says place list (≤60 typed places) and `{id: refillDay}` save replace route/emptied. Live still has 10 `planRouteNodes` nodes and `rsw.survival.v1.emptied` indices. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 208–242 | Base tiers 0–2 Camp/Safehouse/Compound, campfire upgrade, 32/48/64 caps, collector/garden unlocks and dawn supplies. Live: per-piece tiers 1–3 (Camp/Scrap Metal/Painted Steel), upgrade on selected piece, 64 cap, no base-tier upgrade, no collector/garden dawn yields; needs drain continuously. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 247–276 | Entire "simple abstract raid" section: calculation at nightfall, closed gate/door priority, defense 15/25%, storage-only steal cap, damage table. Live: walking actors target weakest barrier; break-in walks to stash; steal up to 3 (floor(total/4), max 3) from richest stash resource and real wallet/haul. |
| `docs/LOOT_AND_BASE_DESIGN.md` | 295–315 | Slice table says one six-key stock replacing haul-to-wallet (live still split; only wood→wood, scrap→metal transfer), base tier 0–2 upgrades (not live), and abstract raid slice (walking raid live). |
| `docs/LOOT_AND_BASE_DESIGN.md` | 320–330 | "What NOT to build yet": no raider figures, no crafting recipes, only 6 stock items/3 rarities. Live has walking raiders, 3 workbench recipes, haul includes meds/fuel, and `loot_places.js` uses 3 rarities with 5 kinds. |
| `docs/BASE_MODULE_API.md` | 3–4 | Says `docs/SURVIVAL_DESIGN.md` does not exist. It exists. |
| `docs/BASE_MODULE_API.md` | 86–93 | Says one site at a time, first record, only placeholder. Live has 8 sites, `listSites`/`selectSite`, claim/move/archive/restore, 7 survey-estimated sites. |
| `docs/BASE_MODULE_API.md` | 112–119 | Says ≤5 merged meshes / `getDrawCalls ≤5`. Live keeps ≤5 intact + ≤5 rubble merged sets and adds one cloned group per new-model piece; `getDrawCalls()` counts all of them. |
| `docs/BASE_MODULE_API.md` | 128–132 | Old save shape omits per-piece `tier`. Live shape has `tier` and persists explicit `hp:0` rubble. |
| `docs/BASE_MODULE_API.md` | 134–139 | "Site switching is not supported" / no `selectSite`. Live `selectSite` exists and the shell archives/switches sites. |
| `docs/BASE_MODULE_API.md` | 213 | "No damage/decay: hp stored and restored, never changed" is incomplete now: hp clamps to 0…max, rubble renders and persists; shell applies damage/repair/upgrades. No module damage setter remains true, but the behavior is live shell-side. |
| `docs/SURVIVAL_PHASE_E_SPEC.md` | 11, 13, 37, 48–60, 252, 349 | Says no raid/AI exists, raid is abstracted with no actors, strength S/3 table, wallet-only steal. Live walking raid actors exist (`night_raid.js`), wave/hit formulas differ, steal uses stash ledger. |
| `docs/SURVIVAL_PHASE_E_SPEC.md` | 17–25 | Says piece HP is never changed, repair cannot trigger, destroyed pieces resurrect on load, scavenge is 1.2 s and serialize/load never called. Live: damage/repair/upgrade and rubble persistence work; search is 0.4 s one-tap; serialize/load are called (day-locked spawn). |
| `docs/SURVIVAL_PHASE_E_SPEC.md` | 222–237, 268, 298, 340 | Faucet/starting kit/meds→cloth/10-node perfect clear; raid repair every 3rd night from night 4; night-4 gate decision. Live: rarity bundles, transfer only wood→wood/scrap→metal, meds/fuel stay haul, raids every night from Day 2. |
| `docs/SURVIVAL_E2_SPEC.md` | 15, 30–48, 111–118, 121–131, 141–162, 183–185 | Spec says every-3rd-night cadence, 1.2 s search, meds→cloth conversion, flat repair table, 240 s Day1 → 120 s Day2+ with bike gate, "strength {30×S}" telegraph, night 4/7/10 S table. Live: every night from Day 2; 240/210/210/210/120 by day; 0.4 s search; meds not converted; repair now tier/HP-fraction based; telegraph uses raider count/repair cost. |
| `docs/SURVIVAL_E3_SPEC.md` | 12–27 (W2–W10), 108, 151, 196–238, 294–301 | W2 full refunds, W9 full-height rubble, W10 hardcoded stops are now fixed; 1.2 s search/10-node timing stale; "stay abstract / actor contract note only" contradicts live walking raiders; night-4 cadence stale. Piece cap 64 still true today but becomes 400 under this contract. |
| `docs/SURVIVAL_DESIGN.md` | 34–35, 127 | Says loot is 10 nodes with hold E/1.2 s or 2 s search. Live is one-tap 0.4 s ring (still 10 route nodes until LOOT-DIRECTOR replaces them). |
| `docs/SURVIVAL_DESIGN.md` | 101–102, 189, 215–228 | First raid on night 4, win on night 10, Camp/Safehouse/Compound/Beacon base tiers. Live: raids from Day 2, no campaign win/night-10 ending, tiers are per-piece 1–3 (and contract expands to 5). |
| `docs/SURVIVAL_DESIGN.md` | 244–285 | MVP 8 pieces, campfire hold-E upgrade, 50% remove refund, hold-E repair, "do not append base pieces to town.buildings". Live: 12 pieces, selected-piece Upgrade, refund = invested×hp/max, repair button, shell appends a rebuilt collider tail to `town.buildings`. |
| `docs/SURVIVAL_DESIGN.md` | 318–336 | Night attacks design: night 4/every third, 3 raiders spawn 40 m from nearest road, steal 1 item/1.5 s, player board swing/hold repair, bedroll wake, strength 90/defense score, heat chance. Live differs: every night from Day 2, 26 m spawn, 2–4 raiders, weakest barrier, stash theft once, leaves at dawn, no raider melee/defense score/heat. |
| `docs/SURVIVAL_DESIGN.md` | 438–455 | Describes `rsw.save.v1` as the save profile. Not built; contract uses `rsw.survival.v2` with migration. |
| `docs/SURVIVAL_BALANCE.md` | 10–20, 54–66, 100–120, 139–162, 224–230 | Whole model assumes 10-node k7/k10 route, 1.2 s searches, copy conversion meds→cloth, 240→120 day length, nights 4/7/10/13, flat repair table, full refund, no upkeep/crafting. Live: rarity bundles, transfer only wood/scrap, 240/210/120 clock, nightly raids from Day 2, tier-scaled HP/repair/refund, 3 recipes, stash ledger. |
| `docs/SURVIVAL_SHELL_DESIGN.md` | 4–6, 25–27, 41, 47–55, 134, 164, 209–224 | Says `SURVIVAL_DESIGN.md` does not exist; build is free-skate only; inventory has only 3 keys; Phase C site switch not built; Phase D decay/repair deferred. Live: survival build at claimed lot, 8 claimable sites, stash/food/water/fuel/parts, damage/repair/upgrades/autosave live. |
| `docs/SURVIVAL_PACING_AUDIT.md` | 35, 227 | Raid cadence listed as nights 4/7/10/13/16. Live: every night from Day 2. |
| `docs/SURVIVAL_OVERLAP_AUDIT.md` | 40–41, 59, 242, 264 | Copy semantics/meds→cloth, HUD scrap/metal mismatch, 1.2 s search, and "rsw.survival.v1 does not exist yet" are stale; live has transfer for wood/scrap, 0.4 s one-tap search, and `rsw.survival.v1` exists. |
| `docs/OBJECTIVES_DAYGATING_SPEC.md` | 20–24 | Says objective persistence is none and store only has `{version,day,emptied,lastReport}`. Live persists/restores `objIndex` in `rsw.survival.v1` via replay and `startSurvivalMode`. |
| `docs/QUALITY_CHECKLIST.md` | 11, 20 | Says tap latches a 1.2 s hold search; live one-tap 0.4 s ring. Storage list omits `rsw.base.claim.v1`, `rsw.base.sites.v1`, `rsw.base.gates.v1`, `rsw.base.stash.v1` and claims `.bak` for saves that do not write one (inventory only). |
| `docs/coverage/*.md` | dated 2026-12-14 snapshots | Many stale live claims (abstract raid, nights 4/7/10, `no raider actors`, 1.2 s search, full refund, old line numbers). Treat as historical evidence, not current truth; examples: `SWARM3_20261214_piecehp.md` (abstract vs physical, lines 43/91/172–226), `SWARM3_20261214_nightloop.md` (lines 63/76/173), `SWARM3_20261214_scavengefeel.md` (lines 195–196), `SWARM3_20261214_raiddir.md` (lines 26–27/50–51), `SWARM3_20261214_hollowdmg.md` (lines 37–69), `SWARM3_20261214_baseprog.md` (lines 39–51), `SWARM3_20261214_safehouse.md` (lines 61/164), `SWARM2_20261214_qasuite.md` (line 40), `SWARM_20261214_qa.md` (line 158). |

### 8.1 Code comments found stale during recon

- `web/loot_places.js:14` says "Sorted rarest-first", but `PLACE_RARITY` arrays are common→uncommon→rare matching `RARITY_ORDER`; LOOT-DIRECTOR fixes the comment and extends to 4 tiers.
- `web/game.js` raid comments still describe the old night-4 cadence/abstract resolver; Lead updates them when wiring SIEGE.
- `web/base_build.js` header still says "Slice 2"; Lead/BUILD-FEEL updates after pre-split.
- `web/game.js` `createSwarm` and `web/scavenge.js` `complete` use `Math.random()` (fence violation for new work); Lead/LOOT-DIRECTOR replace them with seeded PRNG paths.

---

## 9. Owner green-light addendum (2026-12-15, live fan-out)

These rules are active for every worker in this fan-out. If they conflict with earlier text, this section wins.

### 9.1 Live repo jobs to avoid

Another chat is repainting roads onto the terrain. Another chat is building the guided first ten minutes with objectives and HUD goals.

1. **Road, terrain and world-surface freeze.** Do not edit anything under `web/` that draws or measures the road or ground, or any world/terrain data. This includes `web/game.js` (already Lead-only), `web/ground.bin`, `web/ground.json`, `web/building_overrides.js`, `data/game/building_overrides.json`, `data/game/world/**`, `data/world/**`, and any new `web/road*.js`, `web/terrain*.js`, `web/ground*.js`, `web/world*.js`, `data/game/road*.json` or `data/game/terrain*.json`. If you need the road or ground height, call the existing `groundHeight(x, y)` or the injected `sampleGround` callback. Do not copy, re-measure or reimplement ground/road height.
2. **Objectives and onboarding freeze.** Do not edit `web/objectives.js` or rewrite the objective chain or the guided first-ten-minutes flow. BUILD-FEEL may add its own HUD elements (goal strip, cue text) and must keep the objective strip working and visible. New hints must not block, replace or reorder the guided objectives.
3. **Rebase before integration.** Other chats may push while workers run. Workers stay on their own worktree branch tip; the Lead fetches and rebases before merging one worker at a time.

### 9.2 Owner knobs

- **COMMIT_POLICY:** workers do not run git. The Lead merges each worker slice, runs checks, pushes to `feat/rogersville-skate-world` and lets Pages deploy. Keep Pages green after every merge; never leave the branch broken.
- **COMBAT_SCOPE:** traps, barricades, board-swing melee, evade, shove. No guns. Do not add gun items, recipes, POIs or UI.
- **BASE_FREEDOM:** the 8 existing sites, multi-site switching and archives, plus wild claim behind `?wild=1` (STRUCTURE API; Lead wires the URL flag).
- **Lead extra fix:** `base-garden-plot` is scaled in `web/game.js` to its 2 x 2 m footprint and gets real footprint collision. This is Lead-owned; workers do not edit `models/` or `web/game.js`.

### 9.3 Gate order

1. Workers build against this contract in own worktrees and report PASS / ISSUES / BLOCKED.
2. Lead integrates one worker at a time: rebase, merge, run `python3 -m pytest -q` and `node --check` on touched JS, push, confirm Pages is green.
3. Run `node tools/economy_sim.mjs --days 30 --json` and record numbers.
4. Run the real phone playtest at 390x844 on the live link, then two fresh read-only critics.
