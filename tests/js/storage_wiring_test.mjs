// Storage wiring transitions. Run: node tests/js/storage_wiring_test.mjs
import assert from 'node:assert';
import {
  createStorageState, normalizeStorageWiring, serializeStorageWiring,
  migrateProfileStorage, reconcileCrates, addLoot, leftoverFor,
  depositToCrates, withdrawFromCrates, loadTrunk, unloadTrunk,
  pourFuelCan, nextPackUpgrade, applyPackUpgrade,
  stockCounts, payFromStock, raidStealCrates, storageHud, TRUNK_CONTAINER_ID,
} from '../../web/storage_wiring.js';
import { itemsTotal, containerUsage, crateBankItems } from '../../web/storage_system.js';

let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const SITE = 'home-1205';

// Fresh state: starter pack + sedan trunk with the stable hook id.
let s = createStorageState();
eq(s.backpack.defId, 'starter_pack', 'starter pack');
eq(s.vehicle.id, 'vehicle:starter-sedan-1295:trunk', 'trunk hook id');
eq(TRUNK_CONTAINER_ID, 'vehicle:starter-sedan-1295:trunk', 'exported trunk id');
eq(containerUsage(s.vehicle).bulkCap, 120, 'sedan trunk 120');
eq(containerUsage(s.backpack).bulkCap, 24, 'starter pack 24');

// Loot fills the pack in a few searches; leftover stays at the place.
let r = addLoot(s, { wood: 4, food: 2 }, 'place:a'); s = r.state;
ok(r.ok && !r.packFull, 'first loot fits');
r = addLoot(s, { metal: 9 }, 'place:b'); s = r.state; // weight binds
ok(r.packFull, 'metal-heavy loot overflows by weight');
ok(itemsTotal(r.leftover) > 0, 'leftover reported, not deleted');
eq(leftoverFor(s, 'place:b'), r.leftover, 'leftover persisted at place');
ok(s.lastCue.includes('Pack full'), 'pack-full cue set');
// Conservation: added + leftover = rolled.
eq(itemsTotal(r.added) + itemsTotal(r.leftover), 9, 'loot conserved');
// Return trip: unload first, then the leftover fits and clears.
s = reconcileCrates(s, SITE, 1).state;
const dep = depositToCrates(s, SITE); s = dep.state;
ok(itemsTotal(dep.moved) > 0, 'deposit moves haul to crate');
r = addLoot(s, leftoverFor(s, 'place:b'), 'place:b'); s = r.state;
ok(r.ok && !leftoverFor(s, 'place:b'), 'leftover collected on return, place cleared');

// Deposit with no crate: needsCrate cue, haul stays in pack.
let s2 = addLoot(createStorageState(), { wood: 3 }, 'p').state;
let d2 = depositToCrates(s2, SITE);
ok(d2.needsCrate && d2.state.lastCue.includes('crate'), 'no crate -> build-a-crate cue');
eq(d2.state.backpack.items.wood, 3, 'haul kept when no crate');
// Full crate: needsCrate, remainder stays in pack.
s2 = reconcileCrates(s2, SITE, 1).state;
s2.cratesBySite[SITE][0].items.wood = 100; // 200 bulk = full
d2 = depositToCrates(s2, SITE);
ok(d2.needsCrate && d2.state.lastCue.includes('build another crate'), 'full crate cue');
eq(d2.state.backpack.items.wood, 3, 'overflow stays in pack');
// Withdraw fills pack, rest stays crated.
const wd = withdrawFromCrates(
  (() => { const x = reconcileCrates(createStorageState(), SITE, 1).state;
    x.cratesBySite[SITE][0].items.food = 60; return x; })(), SITE);
ok(wd.packFull && wd.state.backpack.items.food > 0, 'withdraw partial by pack cap');
eq(wd.state.backpack.items.food + crateBankItems(wd.state.cratesBySite[SITE]).food, 60,
  'withdraw conserved');

// Trunk load/unload with sedan plank cap (wood <= 12).
let s3 = createStorageState();
s3.backpack.items.wood = 20; // grandfathered haul
const lt = loadTrunk(s3);
eq(lt.state.vehicle.items.wood, 12, 'sedan plank cap binds');
eq(lt.state.backpack.items.wood, 8, 'planks that do not fit stay in pack');
const ut = unloadTrunk(lt.state);
ok(ut.state.backpack.items.wood >= 12, 'unload returns planks to pack');
eq(ut.state.backpack.items.wood + ut.state.vehicle.items.wood, 20, 'trunk conserved');

// Fuel pouring: trunk can -> tank, capped, can spent only on pour.
let s4 = createStorageState();
s4.vehicle.items.fuel = 2;
let pour = pourFuelCan(s4, 70, { canGain: 25 });
ok(pour.ok && pour.tank === 95 && pour.state.vehicle.items.fuel === 1, 'pour trunk can');
pour = pourFuelCan(pour.state, 90, { canGain: 25 });
ok(pour.ok && pour.tank === 100 && pour.poured === 10, 'pour caps at tank');
pour.state.vehicle.items.fuel = 1;
pour = pourFuelCan(pour.state, 100, { canGain: 25 });
ok(!pour.ok && pour.reason === 'tank-full', 'full tank keeps the can');
pour = pourFuelCan(createStorageState(), 10, {});
ok(!pour.ok && pour.reason === 'no-can', 'no can, no pour');

// Pack upgrade ladder via workbench cost data.
let s5 = createStorageState();
eq(nextPackUpgrade(s5).defId, 'trail_pack', 'first upgrade trail pack');
eq(nextPackUpgrade(s5).cost, { cloth: 8, junk: 2 }, 'trail pack cost');
s5.backpack.items.food = 5;
const up = applyPackUpgrade(s5);
ok(up.ok && up.state.backpack.defId === 'trail_pack' && up.state.backpack.items.food === 5,
  'upgrade keeps contents');
eq(containerUsage(up.state.backpack).bulkCap, 36, 'trail pack 36 bulk');

// Stock bridge: wallet first, then crates; all-or-nothing.
let s6 = reconcileCrates(createStorageState(), SITE, 1).state;
s6.cratesBySite[SITE][0].items.wood = 10;
eq(stockCounts(s6, SITE, { wood: 6 }).wood, 16, 'stock = wallet + crates');
const pay = payFromStock(s6, SITE, { wood: 6 }, { wood: 12 });
ok(pay.ok && pay.wallet.wood === 0, 'wallet spent first');
eq(crateBankItems(pay.state.cratesBySite[SITE]).wood, 4, 'crates cover the rest');
const short = payFromStock(s6, SITE, { wood: 1 }, { wood: 99 });
ok(!short.ok && short.missing.wood === 88, 'shortage reported');
eq(crateBankItems(short.state.cratesBySite[SITE]).wood, 10, 'shortage deducts nothing');

// Crate reconcile: build adds, loss spills/merges without deletion.
let s7 = reconcileCrates(createStorageState(), SITE, 2).state;
eq(s7.cratesBySite[SITE].length, 2, 'two stash pieces = two crates');
s7.cratesBySite[SITE][1].items.food = 7;
const lost = reconcileCrates(s7, SITE, 1);
eq(crateBankItems(lost.state.cratesBySite[SITE]).food, 7, 'lost crate merges into survivor');
const lostAll = reconcileCrates(lost.state, SITE, 0);
eq(lostAll.state.backpack.items.food, 7, 'last crate loss spills to pack');
ok(!lostAll.state.cratesBySite[SITE], 'bank removed at zero stash');

// Migration: haul -> backpack whole, wallet untouched, mirror not duplicated.
const mig = migrateProfileStorage({
  haul: { food: 3, wood: 2 }, wallet: { wood: 10, metal: 2, cloth: 6 },
  stashBySite: { [SITE]: { wood: 10, metal: 2, cloth: 6, food: 3 } },
  stashPiecesBySite: { [SITE]: 1 }, currentSiteId: SITE,
});
eq(mig.backpack.items.food, 3, 'haul migrates to backpack');
eq(crateBankItems(mig.cratesBySite[SITE]).wood, 0, 'wallet mirror not duplicated into crate');
eq(mig.cratesBySite[SITE].length, 1, 'stash piece floor keeps its crate');
// Over-cap legacy haul grandfathers.
const mig2 = migrateProfileStorage({ haul: { wood: 40 }, wallet: {}, stashBySite: {}, stashPiecesBySite: {}, currentSiteId: SITE });
eq(mig2.backpack.items.wood, 40, 'over-cap haul kept whole');
ok(containerUsage(mig2.backpack).overfull, 'grandfathered pack reads overfull');

// Raid steal: current cap applied, suggested reported not applied.
let s8 = reconcileCrates(createStorageState(), SITE, 1).state;
s8.cratesBySite[SITE][0].items.food = 100;
const steal = raidStealCrates(s8, SITE);
eq(steal.amount, 3, 'current steal cap 3 applied');
ok(steal.risk.suggestedStealCap > 3, 'suggested scaling reported only');
eq(crateBankItems(steal.state.cratesBySite[SITE]).food, 97, 'steal deducted from crates');

// HUD summary + cues.
const hud = storageHud(s8, SITE);
ok(hud.line.includes('Backpack 0/24') && hud.line.includes('Trunk 0/120')
  && hud.line.includes('Crate 100/200'), 'summary line: ' + hud.line);
eq(hud.encumbrance.id, 'light', 'empty pack is light');
let s9 = createStorageState(); s9.backpack.items.metal = 8; // 16/18 weight
eq(storageHud(s9, SITE).encumbrance.id, 'heavy', 'heavy band near weight cap');
ok(storageHud(s9, SITE).encumbrance.speedMul < 1, 'heavy slows movement');

// Serialize/normalize round-trip + corrupt input.
const rt = normalizeStorageWiring(serializeStorageWiring(s8));
eq(crateBankItems(rt.cratesBySite[SITE]).food, 100, 'round-trip keeps crates');
eq(rt.vehicle.id, TRUNK_CONTAINER_ID, 'round-trip keeps trunk id');
const corrupt = normalizeStorageWiring({ backpack: { defId: 'nope', items: { wood: -2 } }, vehicle: { defId: 'pickup_bed', items: { wood: 5 } } });
eq(corrupt.backpack.defId, 'starter_pack', 'corrupt pack falls back');
eq(corrupt.vehicle.defId, 'sedan_trunk', 'vehicle forced to starter sedan trunk');
eq(corrupt.vehicle.items.wood, 5, 'trunk contents survive normalization');

console.log(`storage_wiring_test: ${n} checks passed`);
