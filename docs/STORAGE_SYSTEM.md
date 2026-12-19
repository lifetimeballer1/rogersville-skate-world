# Storage system — backpack, car, crates

Direction (Tension, 2026-12-18): *"Since the town is so far maybe we need to
spawn in a drivable car with enough gas to get to town and back at least
once. We also need to start working on the storage system (backpack, cars,
crates) we need to make all of those feel valuable."*

This slice is the pure core (`web/storage_system.js`, no DOM/THREE) plus
tests. It does not wire anything into `game.js` / `scavenge.js` / HUD —
that is the next slice, and §6 is its checklist. Lane A owns the physical
starter car; this core gives that car a trunk worth driving back for.

## 1. Why each container is valuable

| Container | Bulk | Weight cap | Valuable because |
|---|---|---|---|
| Starter backpack | 24 | 18 | Always with you. Small, and **weight** is the real limit. |
| Trail pack | 36 | 26 | First upgrade: +50% room, same fuel limit. |
| Frame pack | 52 | 38 | Load rides on hips: same haul feels a band lighter. |
| Expedition pack | 72 | 52 | Town-run hauler. Still less than any car. |
| Hatchback | 90 | 180 | Small car, small hatch (wood ≤ 8, fuel ≤ 3). |
| Sedan trunk | 120 | 220 | 5 backpacks, but planks barely fit (wood ≤ 12, fuel ≤ 4). |
| SUV cargo | 180 | 320 | Seats down: long loads fit (wood ≤ 24, fuel ≤ 6). |
| Pickup bed | 260 | 500 | Planks unlimited, 10 cans — but open to the sky. |
| Storage crate (each) | 200 | 600 | Largest, safest, **raid target**. Build more = store more. |
| Reinforced crate | 320 | 900 | Late-game bulk. |

The backpack is convenience, the car is *reach* (it is only useful where it
is parked — parking becomes a decision), and crates are *security with a
price* (raiders steal from base storage). No container is just a bigger
backpack: the sedan's plank cap means a wood run wants the pickup, and the
pack's weight cap means a metal run wants the car even when bulk remains.

## 2. Resource weight/bulk

| Resource | Bulk | Weight | Value (chits) | Rationale |
|---|---|---|---|---|
| wood | 2 | 1.5 | 1 | Planks: bulky and long (`long` load). |
| metal | 1 | 2.0 | 2 | Dense: small but the heaviest thing you carry. |
| cloth | 1 | 0.4 | 2 | Light, compressible. |
| parts | 1 | 0.8 | 5 | Small and precious — worth pack space. |
| food | 1 | 0.5 | 1 | One meal. |
| water | 1 | 1.0 | 1 | One bottle; water is heavy. |
| fuel | 2 | 2.0 | 3 | One sealed can. |
| junk | 2 | 1.2 | 1 | Awkward salvage shapes; salvage fodder. |
| chits | 0 | 0 | 1 | Scrip in a pocket. Taxing trade helps nobody. |

Fuel rules: `fuel` in any container is **sealed cans**. Tank fuel is
vehicle state, never a container item; pouring a can into the tank is a
wiring action (`removeFromContainer(trunk, {fuel:1})`, then add tank fuel).
Per-container can caps (pack 2–4, sedan 4, SUV 6, pickup 10) stop the trunk
from becoming an infinite gas station and make fuel runs a real trip.

## 3. Calibration math (from the repo, not vibes)

Loot bundles (`web/loot_places.js`), average bulk/weight per rarity:

| Rarity | Avg items | Avg bulk | Avg weight |
|---|---|---|---|
| common | 2.4 | 3.4 | 3.0 |
| uncommon | 4.0 | 5.5 | 4.9 |
| rare | 5.0 | 6.2 | 6.3 |
| legendary | 13.8 | 17.8 | 16.8 |

Expected yield per search (rarity odds × bundle averages):

| Place | Items | Bulk | Weight |
|---|---|---|---|
| container | ~3.1 | ~4.0 | ~3.7 |
| house | ~3.6 | ~4.9 | ~4.4 |
| store | ~3.8 | ~5.1 | ~4.7 |

Consequences at starter-pack size (24 bulk / 18 weight):

- A normal loot run **fills the backpack in ~4–5 searches** (weight binds
  first on metal-heavy rolls, bulk on wood/junk rolls). One legendary
  bundle (~18 bulk) nearly fills it alone — jackpot means "go home now."
- A sedan trunk (120 bulk) hauls **5 full backpacks**; a pickup bed (260)
  hauls ~11. The car trip to town is worth it; walking home is the tax.
- One crate (200 bulk) holds e.g. 50 food + 50 water + 50 wood (200 bulk)
  — **days of stock**, and a second crate is a visible base upgrade.
- Starting kit (wallet wood 10 / metal 2 / cloth 6 = 28 bulk, 21.4 weight)
  deliberately does **not** fit the starter pack: it is base stock, not
  carry. Wiring must not dump the wallet into the backpack.
- Build/repair costs are small against these caps (bandage cloth 2,
  field repair metal 3, harden metal 4 + cloth 2; barricade tiers
  wood 3–4): one pack-load funds several crafts, one crate funds a build
  project. Storage pressure comes from hauling, not from crafting.
- Raid steal today is `min(3, max(1, total/4), richest)` — at most 3 items
  no matter how full the crates are. `raidRisk()` reports that honestly as
  `currentStealCap` and also a `suggestedStealCap` (8% of stored bulk,
  capped 12) if crates should feel riskier as they fill. **That change is
  Tension's call; the core does not silently rebalance raids.**

Encumbrance (backpack weight ratio → wiring multipliers):

| Band | Ratio | Speed | Stamina drain |
|---|---|---|---|
| Light | ≤ 50% | ×1.00 | ×1.00 |
| Loaded | ≤ 75% | ×0.92 | ×1.25 |
| Heavy | ≤ 100% | ×0.80 | ×1.60 |
| Overloaded | > 100% | ×0.60 | ×2.20 |

Overloaded only happens via grandfathering (below) — you can always walk
home with an old save's haul, just slowly.

## 4. Rules that protect the player

- **Conservation:** every operation returns `added`/`leftover`,
  `removed`/`missing`, or `moved`/`leftover`/`missing`. Overflow is never
  silently deleted; a transfer that does not fit puts the remainder back
  in the source. Inputs are never mutated.
- **Grandfathering:** old unlimited saves migrate whole. Haul → backpack
  even if over cap (accepts nothing new until drained); stash → as many
  crates as it needs. Unknown legacy keys come back as `unmapped`.
- **Crate overflow** returns `needsCrate: true` — the intended fix is
  building another crate, and the HUD can say so.
- **Deterministic partial fills** in `RESOURCE_IDS` order, so "what fit"
  is predictable and testable.

## 5. API (what wiring calls)

Containers are plain objects `{id, defId, kind, items}`.

- `createContainer(defId, items?, {id})`, `normalizeContainer(raw, fallback)`
- `containerUsage(c)` → bulk/weight used+cap+free, value, overfull flags
- `fitAmount(c, resource, want?)`, `canFit(c, bundle)`
- `addToContainer(c, bundle)`, `removeFromContainer(c, bundle)`
- `transfer(from, to, bundle?)` (default bundle = everything)
- `encumbrance(pack)` → band + speed/stamina multipliers
- `changeContainerDef(pack, newDefId)` (upgrades; downgrade grandfathers)
- `crateBankUsage(crates)`, `addToCrates`, `removeFromCrates`,
  `transferToCrates(from, crates, bundle?)`,
  `transferFromCrates(crates, to, bundle?)`, `crateBankItems(crates)`
- `containerValue(c)`, `raidRisk(crates)`
- `storageSummaryLine(entries)` → `"Backpack 18/24 · Trunk 40/120 · Crate 90/200"`;
  `storageSummary(entries)` for the detailed rows
- `serializeStorageState(state)` / `normalizeStorageState(raw)` /
  `migrateLegacyStorage({haul, stash, stashPieces, wallet})`

## 6. Wiring checklist (next slice, shared files)

1. **Save** (`survival_save.js`): add `storage` to the profile via
   `serializeStorageState`; on load, `normalizeStorageState`, and for
   pre-storage saves `migrateLegacyStorage` from haul + per-site stash
   (stashPieces = intact `stash` pieces at the claimed site). Keep the
   wallet as-is; do not merge wallet into the backpack.
2. **Scavenge** (`scavenge.js`): searching a place calls
   `addToContainer(backpack, bundle)`; `leftover` stays in the loot place
   (or drops as a ground bundle) with a "Pack full" HUD cue — never
   delete it. `haulWeight()` becomes `containerUsage(backpack).weight`.
3. **Movement** (`game.js`): apply `encumbrance(backpack).speedMul` /
   `staminaMul` to walk/skate/stamina. Overloaded must still allow the
   ride home.
4. **Car** (with Lane A's starter car): trunk container id tied to the
   vehicle; interact prompt when near the parked car opens
   `transfer(backpack, trunk)` / reverse. Pouring fuel =
   `removeFromContainer(trunk, {fuel:1})` + tank += can size (Lane A
   defines tank units; starter car spawns with town-and-back fuel).
5. **Base crates**: each intact `stash` piece = one `storage_crate` in the
   bank for that site; deposit/withdraw via `transferToCrates` /
   `transferFromCrates`; `needsCrate` → "Build another crate" cue.
   Raid steal reads `raidRisk(crates)`; decide current vs suggested cap.
6. **HUD** (`survival_hud.js`): `storageSummaryLine` in the survival HUD;
   encumbrance band label next to the pack; full-pack and needs-crate
   cues from the result flags, not recomputed guesses.
7. **Pack upgrades**: `upgradeCost` data exists; where packs are found/
   crafted (loot duffel? workbench?) is a design decision, not core.

## 7. Decisions for Tension to veto

1. Starter pack fills in ~4–5 searches — tight enough that the car matters
   on day 1, loose enough to loot a house. Veto if runs should be longer.
2. Sedan plank cap (wood ≤ 12): makes vehicle *type* matter. Veto if it
   reads as arbitrary when the starter car is a sedan.
3. Raid steal scaling (`suggestedStealCap`) is reported, not applied.
4. Chits weightless; fuel cans capped per container.
5. Crate build cost data (wood 8 + metal 2) is a proposal for wiring;
   the existing `stash` piece cost, whatever wiring chooses, should match.

## 8. Wiring status (slice 2, local)

Implemented in `web/storage_wiring.js` (pure transitions) + shell hooks:
save persist/migrate (`survival_save.js` `profile.storage`; legacy stash
mirror subtracted at the current site so stock is not duplicated, wallet
untouched), loot → backpack with persisted per-place leftover and
"Pack full" cue (re-search collects the leftover), encumbrance in
walk/skate speed + stamina, backpack ↔ sedan trunk at the car's rear
(side prompt still drives; trunk id `vehicle:starter-sedan-1295:trunk`),
fuel-can pouring from the trunk, crate deposit/withdraw at an intact
stash piece (`needsCrate` → "build another crate"; losing a stash merges
or spills contents, never deletes), HUD summary line + encumbrance band
+ cues, and build/craft costs drawing wallet-first then crates so
deposited stock builds. Instant haul→wallet conversion and auto fuel
pour are removed: banking is at a crate, pouring at the trunk.

Decisions for Tension to veto:
- Pack upgrades are crafted at a workbench for the §5 `upgradeCost`
  (deterministic ladder) rather than found as loot duffels.
- Raid steal still uses the current cap (max 3); `suggestedStealCap`
  scaling is reported in the steal result, not applied (§7.3).
- Stash piece build cost stays the existing wood 6 (not the §7.5
  wood 8 + metal 2 proposal).
- Backpack persists across death/runs; death-cost is a later slice.
