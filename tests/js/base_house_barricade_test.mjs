// Barricade tier path for all three Lee Street house openings.
// Run by tests/test_base_house_gaps.py (pytest).
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  BARRICADE_TIER_NAMES, BARRICADE_TIER_HINTS, HOUSE_SPEC, OPENING_IDS,
  createBaseHouseSite,
} from '../../web/base_house_site.js';

const EXPECTED = {
  front_door: {
    hp: [0, 100, 160, 240],
    cost: [null, { wood: 4 }, { metal: 2, wood: 2 }, { parts: 1, metal: 2 }],
  },
  front_window_1: {
    hp: [0, 60, 110, 170],
    cost: [null, { wood: 3 }, { metal: 2, wood: 1 }, { parts: 1, metal: 2 }],
  },
  front_window_2: {
    hp: [0, 60, 110, 170],
    cost: [null, { wood: 3 }, { metal: 2, wood: 1 }, { parts: 1, metal: 2 }],
  },
};
const TIER_NAMES = ['Open', 'Makeshift', 'Mended', 'Proper'];

assert.deepEqual(BARRICADE_TIER_NAMES, { 0: 'Open', 1: 'Makeshift', 2: 'Mended', 3: 'Proper' });
assert.match(BARRICADE_TIER_HINTS[1], /wood/);
assert.match(BARRICADE_TIER_HINTS[2], /scrap/);
assert.match(BARRICADE_TIER_HINTS[3], /parts/);
assert.deepEqual([...OPENING_IDS], ['front_door', 'front_window_1', 'front_window_2']);

let checked = 0;
for (const id of OPENING_IDS) {
  const exp = EXPECTED[id];
  assert.deepEqual(HOUSE_SPEC.openings[id].hp, exp.hp, id + ' hp table');
  assert.deepEqual(HOUSE_SPEC.openings[id].cost, exp.cost, id + ' cost table');

  const scene = new THREE.Scene();
  const house = createBaseHouseSite({ THREE, scene });
  const inv = { wood: 20, metal: 10, parts: 5 };
  const startInv = { ...inv };

  let info = house.getUIInfo();
  let ui = info.openings.find((o) => o.id === id);
  assert.equal(ui.tier, 0);
  assert.equal(ui.tierName, 'Open');
  assert.equal(ui.hp, 0);
  assert.equal(ui.maxHp, 0);
  assert.equal(ui.nextTierName, 'Makeshift');
  assert.deepEqual(ui.nextCost, exp.cost[1]);

  for (let tier = 1; tier <= 3; tier++) {
    const cost = house.costFor(id);
    assert.deepEqual(cost, exp.cost[tier], id + ' tier ' + tier + ' cost');
    assert.equal(ui.nextTierName, TIER_NAMES[tier], id + ' next tier name shown before upgrade');
    for (const [k, v] of Object.entries(cost)) {
      assert.ok(inv[k] >= v, 'inventory can pay ' + k);
      inv[k] -= v;
    }
    const r = house.barricade(id);
    assert.equal(r.ok, true, id + ' barricade tier ' + tier);
    assert.equal(r.tier, tier);
    assert.equal(r.hp, exp.hp[tier], id + ' tier ' + tier + ' hp');
    assert.equal(r.maxHp, exp.hp[tier]);
    assert.equal(r.name, TIER_NAMES[tier]);

    info = house.getUIInfo();
    ui = info.openings.find((o) => o.id === id);
    assert.equal(ui.tier, tier);
    assert.equal(ui.tierName, TIER_NAMES[tier], id + ' UI tier name');
    assert.equal(ui.tierHint, BARRICADE_TIER_HINTS[tier]);
    assert.equal(ui.hp, exp.hp[tier], id + ' UI hp shown');
    assert.equal(ui.maxHp, exp.hp[tier], id + ' UI max hp shown');
    if (tier < 3) {
      assert.equal(ui.nextTierName, TIER_NAMES[tier + 1]);
      assert.deepEqual(ui.nextCost, exp.cost[tier + 1]);
    } else {
      assert.equal(ui.nextCost, null);
      assert.equal(house.costFor(id), null);
      assert.equal(house.barricade(id).reason, 'max-tier');
    }

    const persisted = house.serialize().openings[id];
    assert.equal(persisted.tier, tier);
    assert.equal(persisted.hp, exp.hp[tier]);
    assert.equal(persisted.maxHp, exp.hp[tier]);
    const reloaded = createBaseHouseSite({ THREE, scene: new THREE.Scene() });
    reloaded.load(house.serialize());
    const rl = reloaded.getUIInfo().openings.find((o) => o.id === id);
    assert.equal(rl.tier, tier);
    assert.equal(rl.hp, exp.hp[tier]);
  }

  assert.deepEqual(inv, {
    wood: startInv.wood - (exp.cost[1].wood + (exp.cost[2].wood || 0)),
    metal: startInv.metal - ((exp.cost[2].metal || 0) + (exp.cost[3].metal || 0)),
    parts: startInv.parts - (exp.cost[3].parts || 0),
  }, id + ' inventory charged wood, metal/scrap and parts');
  console.log('PASS barricade path ' + id + ': ' + exp.hp.slice(1).join(' -> ') + ' hp; charged wood/metal(parts) ' + JSON.stringify(inv));
  checked++;
}

assert.equal(checked, 3);
console.log('PASS base house barricade test: 3 openings, all tiers, UI hp/cost and inventory charge');
