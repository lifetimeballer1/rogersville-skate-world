// Storage core: backpack / vehicle / crates. Run: node tests/js/storage_system_test.mjs
import assert from 'node:assert';
import {
  RESOURCE_IDS, RESOURCE_STORAGE, CONTAINER_DEFS,
  BACKPACK_DEF_IDS, VEHICLE_DEF_IDS, CRATE_DEF_IDS,
  normalizeItems, itemsBulk, itemsWeight, itemsValue, itemsTotal,
  createContainer, normalizeContainer, containerUsage, fitAmount, canFit,
  addToContainer, removeFromContainer, transfer,
  encumbrance, changeContainerDef,
  crateBankUsage, addToCrates, removeFromCrates,
  transferToCrates, transferFromCrates, crateBankItems,
  containerValue, raidRisk, storageSummaryLine, storageSummary,
  serializeStorageState, normalizeStorageState, migrateLegacyStorage,
} from '../../web/storage_system.js';

let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const sumItems = (list) => list.reduce((s, items) => {
  for (const id of RESOURCE_IDS) s[id] += items[id] || 0;
  return s;
}, Object.fromEntries(RESOURCE_IDS.map((id) => [id, 0])));

// ---- resource table sanity -------------------------------------------------
for (const id of RESOURCE_IDS) ok(RESOURCE_STORAGE[id], `storage spec for ${id}`);
ok(RESOURCE_STORAGE.chits.bulk === 0 && RESOURCE_STORAGE.chits.weight === 0, 'chits weightless/bulkless');
ok(RESOURCE_STORAGE.metal.weight > RESOURCE_STORAGE.wood.weight, 'metal denser than wood');
ok(RESOURCE_STORAGE.wood.bulk > RESOURCE_STORAGE.metal.bulk, 'wood bulkier than metal');
ok(RESOURCE_STORAGE.fuel.bulk === 2, 'fuel can is 2 bulk');

// ---- definitions: each container valuable for a different reason -----------
eq(BACKPACK_DEF_IDS, ['starter_pack', 'trail_pack', 'frame_pack', 'expedition_pack'], 'pack ladder');
for (let i = 1; i < BACKPACK_DEF_IDS.length; i++) {
  const a = CONTAINER_DEFS[BACKPACK_DEF_IDS[i - 1]], b = CONTAINER_DEFS[BACKPACK_DEF_IDS[i]];
  ok(b.bulkCap > a.bulkCap && b.weightCap > a.weightCap, `upgrade ${BACKPACK_DEF_IDS[i]} bigger both ways`);
}
ok(CONTAINER_DEFS.sedan_trunk.bulkCap < CONTAINER_DEFS.suv_cargo.bulkCap, 'sedan < SUV');
ok(CONTAINER_DEFS.suv_cargo.bulkCap < CONTAINER_DEFS.pickup_bed.bulkCap, 'SUV < pickup bed');
ok(CONTAINER_DEFS.pickup_bed.bulkCap < CONTAINER_DEFS.storage_crate.bulkCap * 2, 'crate bank outscales one truck');
ok(CONTAINER_DEFS.expedition_pack.bulkCap < CONTAINER_DEFS.sedan_trunk.bulkCap, 'best pack still not a car');
ok(VEHICLE_DEF_IDS.length === 4 && CRATE_DEF_IDS.length === 2, 'vehicle/crate defs present');
ok(CONTAINER_DEFS.sedan_trunk.resourceCaps.wood < CONTAINER_DEFS.suv_cargo.resourceCaps.wood, 'planks: sedan < SUV');
ok(CONTAINER_DEFS.pickup_bed.resourceCaps.wood === undefined, 'pickup bed: planks unlimited');
ok(CONTAINER_DEFS.starter_pack.resourceCaps.fuel === 2, 'two cans on your back');

// ---- calibration anchors (docs/STORAGE_SYSTEM.md math) ---------------------
// Expected bulk per house search ~4.85 -> starter pack (24) fills in ~5.
ok(CONTAINER_DEFS.starter_pack.bulkCap / 4.85 >= 4 && CONTAINER_DEFS.starter_pack.bulkCap / 4.85 <= 6,
  'starter pack fills in a few searches');
// Sedan trunk hauls several backpacks.
ok(CONTAINER_DEFS.sedan_trunk.bulkCap / CONTAINER_DEFS.starter_pack.bulkCap >= 4, 'trunk = several packs');
// One crate holds e.g. 50 food + 50 water + 50 wood of stock.
ok(itemsBulk({ food: 50, water: 50, wood: 50 }) <= CONTAINER_DEFS.storage_crate.bulkCap,
  'crate holds days of food/water plus timber');

// ---- normalize / corrupt input ---------------------------------------------
eq(normalizeItems(null).items.wood, 0, 'null items -> zeros');
eq(normalizeItems({ wood: -3, metal: 2.9, cloth: 'x', parts: Infinity }).items,
  { wood: 0, metal: 2, cloth: 0, parts: 0, food: 0, water: 0, fuel: 0, junk: 0, chits: 0 },
  'negative/fractional/corrupt counts cleaned');
eq(normalizeItems({ scrap: 4, meds: 3 }).items.metal, 4, 'legacy scrap -> metal');
eq(normalizeItems({ scrap: 4, meds: 3 }).items.cloth, 3, 'legacy meds -> cloth');
eq(normalizeItems({ gems: 7 }).unknown, { gems: 7 }, 'unknown keys reported, not swallowed');
ok(createContainer('nope') === null, 'unknown def -> null');
ok(normalizeContainer(null).defId === 'starter_pack', 'corrupt container -> starter pack');
ok(normalizeContainer({ defId: 'bogus', items: { wood: 2 } }).items.wood === 2, 'bogus def keeps items');

// ---- capacity by bulk and by weight ----------------------------------------
const pack = createContainer('starter_pack');
ok(fitAmount(pack, 'cloth') === 24, 'bulk binds cloth at 24');
ok(fitAmount(pack, 'metal') === 9, 'weight binds metal at 9 (18/2)');
ok(fitAmount(pack, 'wood') === 12, 'bulk binds wood at 12 (24/2), weight would allow 12 too');
ok(fitAmount(pack, 'fuel') === 2, 'fuel cap binds at 2 cans');
ok(fitAmount(pack, 'chits') === Number.MAX_SAFE_INTEGER, 'chits never fill the pack');
ok(fitAmount(pack, 'gems') === 0, 'unknown resource fits nowhere');
ok(canFit(pack, { wood: 6, metal: 3, cloth: 4 }), 'mixed bundle fits (20 bulk, 16.6 weight)');
ok(!canFit(pack, { wood: 6, metal: 4, cloth: 4 }), 'same bundle +1 metal is overweight (18.6 > 18)');
ok(!canFit(pack, { metal: 10 }), 'overweight bundle does not fit');
ok(!canFit(pack, { junk: 13 }), 'over-bulk bundle does not fit');

// ---- add: partial fill, leftover returned, input untouched -----------------
const before = createContainer('starter_pack', { metal: 8 });
const addRes = addToContainer(before, { metal: 5, cloth: 3 });
ok(addRes.added.metal === 1 && addRes.leftover.metal === 4, 'weight partial: 1 of 5 metal fits');
ok(addRes.added.cloth === 0 && addRes.leftover.cloth === 3, 'full pack takes no cloth either');
ok(addRes.partial && !addRes.ok, 'partial flag set');
ok(before.items.metal === 8, 'input container not mutated');
eq(sumItems([addRes.added, addRes.leftover]), normalizeItems({ metal: 5, cloth: 3 }).items,
  'added + leftover = requested (conservation)');
const zeroAdd = addToContainer(pack, { wood: 0, metal: -2 });
ok(zeroAdd.ok && itemsTotal(zeroAdd.added) === 0, 'zero/negative add is a no-op success');

// ---- remove: missing reported ----------------------------------------------
const remRes = removeFromContainer(createContainer('starter_pack', { wood: 3 }), { wood: 5, food: 1 });
ok(remRes.removed.wood === 3 && remRes.missing.wood === 2 && remRes.missing.food === 1, 'missing reported');
ok(remRes.container.items.wood === 0 && remRes.partial, 'remove drains what exists');

// ---- transfer conservation --------------------------------------------------
const src = createContainer('starter_pack', { wood: 10, metal: 4, cloth: 2 });
const dst = createContainer('sedan_trunk', { wood: 10 }); // wood cap 12
const tr = transfer(src, dst);
ok(tr.moved.wood === 2 && tr.leftover.wood === 8, 'sedan plank cap leaves 8 wood behind');
ok(tr.moved.metal === 4 && tr.moved.cloth === 2, 'rest moves');
eq(sumItems([tr.from.items, tr.to.items]), sumItems([src.items, dst.items]),
  'transfer conserves every item');
const trAll = transfer(src, createContainer('pickup_bed'));
ok(trAll.ok && itemsTotal(trAll.from.items) === 0, 'pickup bed takes the whole pack');
const trMissing = transfer(src, dst, { food: 3 });
ok(trMissing.missing.food === 3 && itemsTotal(trMissing.moved) === 0, 'transfer of absent items -> missing');
eq(sumItems([trMissing.from.items, trMissing.to.items]), sumItems([src.items, dst.items]),
  'failed transfer conserves too');

// ---- per-vehicle capacities -------------------------------------------------
ok(fitAmount(createContainer('sedan_trunk'), 'fuel') === 4, 'sedan: 4 cans');
ok(fitAmount(createContainer('suv_cargo'), 'fuel') === 6, 'SUV: 6 cans');
ok(fitAmount(createContainer('pickup_bed'), 'fuel') === 10, 'pickup: 10 cans');
ok(fitAmount(createContainer('sedan_trunk'), 'wood') === 12, 'sedan: 12 planks');
ok(fitAmount(createContainer('pickup_bed'), 'wood') === 130, 'pickup: bulk-bound planks');
const fuelHaul = addToContainer(createContainer('sedan_trunk'), { fuel: 9 });
ok(fuelHaul.added.fuel === 4 && fuelHaul.leftover.fuel === 5, 'extra cans stay behind, not deleted');

// ---- encumbrance thresholds -------------------------------------------------
const encAt = (metal) => encumbrance(createContainer('starter_pack', { metal }));
ok(encAt(4).id === 'light' && encAt(4).speedMul === 1, '8/18 weight = light');
ok(encAt(6).id === 'loaded' && encAt(6).speedMul < 1, '12/18 = loaded, slower');
ok(encAt(8).id === 'heavy' && encAt(8).staminaMul > 1.25, '16/18 = heavy, stamina cost');
ok(encAt(12).id === 'over' && encAt(12).speedMul === 0.6, 'grandfathered overload = over');
ok(encumbrance(createContainer('frame_pack', { metal: 8 })).id === 'light',
  'same load feels light in a frame pack');

// ---- upgrades / downgrade grandfathering ------------------------------------
const loaded = createContainer('starter_pack', { wood: 12 });
const upgraded = changeContainerDef(loaded, 'trail_pack');
ok(upgraded.ok && upgraded.container.items.wood === 12 && !upgraded.usage.overfull, 'upgrade keeps items, room to spare');
const downgraded = changeContainerDef(createContainer('expedition_pack', { cloth: 60 }), 'starter_pack');
ok(downgraded.container.items.cloth === 60, 'downgrade deletes nothing');
ok(downgraded.usage.overfull, 'downgraded pack is overfull');
ok(fitAmount(downgraded.container, 'cloth') === 0, 'overfull pack accepts nothing new');
const drained = removeFromContainer(downgraded.container, { cloth: 40 });
ok(!containerUsage(drained.container).overfull, 'draining back under cap clears overfull');
ok(changeContainerDef(loaded, 'bogus').ok === false, 'unknown upgrade rejected');

// ---- crates: stacking, overflow, building more matters ----------------------
const oneCrate = [createContainer('storage_crate', null, { id: 'crate-1' })];
const crateAdd = addToCrates(oneCrate, { wood: 120 }); // 240 bulk > 200
ok(crateAdd.added.wood === 100 && crateAdd.leftover.wood === 20 && crateAdd.needsCrate,
  'one crate overflows at 100 wood, leftover returned');
const twoCrates = [...crateAdd.crates, createContainer('storage_crate', null, { id: 'crate-2' })];
const crateAdd2 = addToCrates(twoCrates, crateAdd.leftover);
ok(crateAdd2.ok && crateBankUsage(crateAdd2.crates).bulk === 240, 'second crate holds the overflow');
ok(crateBankUsage(crateAdd2.crates).bulkCap === 400, 'crate bank capacity stacks per crate');
const crateRem = removeFromCrates(crateAdd2.crates, { wood: 110 });
ok(crateRem.removed.wood === 110 && crateBankItems(crateRem.crates).wood === 10, 'remove drains across crates');
eq(sumItems([crateRem.removed, crateBankItems(crateRem.crates)]),
  normalizeItems({ wood: 120 }).items, 'crate add/remove conserves');
ok(addToCrates([], { wood: 1 }).leftover.wood === 1, 'no crates = nowhere to put it');

// ---- container <-> crate bank transfers -------------------------------------
const haulPack = createContainer('starter_pack', { wood: 6, food: 2 });
const deposit = transferToCrates(haulPack, oneCrate);
ok(deposit.ok && itemsTotal(deposit.from.items) === 0, 'deposit whole pack into crate');
eq(crateBankItems(deposit.crates), normalizeItems({ wood: 6, food: 2 }).items, 'crate received the haul');
const withdraw = transferFromCrates(deposit.crates, createContainer('starter_pack'), { wood: 4 });
ok(withdraw.moved.wood === 4 && crateBankItems(withdraw.crates).wood === 2, 'withdraw part back to pack');
const withdrawAll = transferFromCrates(
  [createContainer('storage_crate', { cloth: 100 })], createContainer('starter_pack'));
ok(withdrawAll.moved.cloth === 24 && withdrawAll.leftover.cloth === 76,
  'withdraw-all is pack-limited, rest stays in crate');
eq(sumItems([withdrawAll.to.items, crateBankItems(withdrawAll.crates)]),
  normalizeItems({ cloth: 100 }).items, 'withdraw-all conserves');

// ---- value / risk / HUD summary ---------------------------------------------
ok(containerValue(createContainer('starter_pack', { parts: 2, fuel: 1 })) === 13, 'chit value sums');
const risk = raidRisk([createContainer('storage_crate', { wood: 40, food: 10 })]);
ok(risk.itemCount === 50 && risk.richest === 'wood', 'raid risk sees the stockpile');
ok(risk.currentStealCap === 3, 'current steal formula preserved: min(3, 50/4, 40)');
ok(risk.suggestedStealCap > risk.currentStealCap, 'suggested cap scales with stored bulk');
ok(raidRisk([]).currentStealCap === 0, 'empty base, nothing to steal');
const line = storageSummaryLine([
  { container: createContainer('starter_pack', { cloth: 18 }) },
  { container: createContainer('sedan_trunk', { cloth: 40 }) },
  { crates: [createContainer('storage_crate', { cloth: 90 })] },
]);
ok(line === 'Backpack 18/24 · Trunk 40/120 · Crate 90/200', `HUD line format: ${line}`);
const summary = storageSummary([
  { container: createContainer('starter_pack', { metal: 8 }) },
  { crates: [createContainer('storage_crate', { wood: 10 }), createContainer('storage_crate')] },
]);
ok(summary.rows[0].encumbrance.id === 'heavy', 'summary carries encumbrance');
ok(summary.rows[1].risk.crateCount === 2, 'summary carries crate risk');

// ---- save round-trip + migration without loss -------------------------------
const state = {
  backpack: createContainer('trail_pack', { wood: 5, chits: 30 }, { id: 'backpack' }),
  vehicle: createContainer('suv_cargo', { fuel: 3 }, { id: 'car-1' }),
  crates: [createContainer('storage_crate', { food: 20 }, { id: 'crate-1' })],
};
const roundTrip = normalizeStorageState(JSON.parse(JSON.stringify(serializeStorageState(state))));
eq(roundTrip.backpack.items, state.backpack.items, 'backpack survives save round-trip');
eq(roundTrip.vehicle.items, state.vehicle.items, 'vehicle survives save round-trip');
eq(roundTrip.crates[0].items, state.crates[0].items, 'crate survives save round-trip');
ok(normalizeStorageState(null).backpack.defId === 'starter_pack', 'empty save -> starter state');
ok(normalizeStorageState({ backpack: { defId: 'bogus', items: { wood: 'x' } } }).backpack.items.wood === 0,
  'corrupt save fields cleaned');

const legacyHaul = { wood: 40, metal: 25, cloth: 30, food: 12, junk: 9, chits: 55 };
const legacyStash = { wood: 300, metal: 120, cloth: 80, parts: 15, food: 60, water: 60, fuel: 8, junk: 40 };
const mig = migrateLegacyStorage({
  haul: legacyHaul, stash: legacyStash, stashPieces: 1,
  wallet: { wood: 10, metal: 2, cloth: 6 },
});
eq(mig.state.backpack.items, normalizeItems(legacyHaul).items, 'old haul kept whole in backpack');
ok(mig.grandfathered, 'old unlimited haul is grandfathered overfull, not trimmed');
eq(crateBankItems(mig.state.crates), normalizeItems(legacyStash).items, 'old stash kept whole in crates');
ok(mig.cratesCreated >= 3, `enough crates created for old stash (${mig.cratesCreated})`);
eq(mig.wallet, { wood: 10, metal: 2, cloth: 6 }, 'wallet untouched by migration');
eq(sumItems([mig.state.backpack.items, crateBankItems(mig.state.crates)]),
  sumItems([normalizeItems(legacyHaul).items, normalizeItems(legacyStash).items]),
  'migration conserves every item');
const migEmpty = migrateLegacyStorage({ stashPieces: 1 });
ok(migEmpty.cratesCreated === 1 && !migEmpty.grandfathered, 'empty base keeps its one crate');
const migUnknown = migrateLegacyStorage({ haul: { gems: 3, wood: 1 } });
eq(migUnknown.unmapped, { gems: 3 }, 'unmapped legacy keys surfaced');
ok(migUnknown.state.backpack.items.wood === 1, 'known keys still migrate beside unknown ones');
// Starting kit does not fit a starter pack: it belongs in base storage.
ok(!canFit(createContainer('starter_pack'), { wood: 10, metal: 2, cloth: 6 }),
  'starting kit (28 bulk) exceeds starter pack: base storage, not backpack');

console.log(`storage_system_test: ${n} checks passed`);
