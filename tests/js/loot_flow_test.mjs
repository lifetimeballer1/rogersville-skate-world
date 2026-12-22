// Loot flow: single event emission after the capacity gate, leftover
// re-search safety, early lockpick range, broadcast expiry and noiseRadius.
// Run: node tests/js/loot_flow_test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';
import * as THREE from '../../web/three.module.js';

const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const { createScavenge } = await import('../../web/scavenge.js');
const { createLootDirector } = await import('../../web/loot_director.js');
const { hash32, makeRng } = await import('../../web/prng.js');
const { START_1295 } = await import('../../web/start_route.js');

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

const NO_JACKPOT_TABLES = {
  jackpot: { chance: 0 },
  keys: { chance: { common: 0, uncommon: 0, rare: 0, legendary: 0 } },
};

function searchOnce(loot, place) {
  loot.update(0, { x: place.x, y: place.y, z: 0 }, false);
  return loot.interactNow();
}

// ---- 1. gate runs before events; events fire once; leftovers persist ------
{
  const place = {
    id: 'house:themed', kind: 'house', x: 100, y: 100, access: 'interior',
    lootTheme: 'cupboard', guaranteeLockpick: true, noiseRadius: 17,
  };
  const order = [];
  const events = [];
  const gateCalls = [];
  let leftoverStore = {};
  let fullFirst = true;
  const onEvent = (type, payload) => {
    order.push('event:' + type);
    events.push({ type, payload });
  };
  const director = createLootDirector({
    seed: 9, places: [place], day: 1, tables: NO_JACKPOT_TABLES, onEvent,
  });
  const loot = createScavenge({
    scene: new THREE.Scene(), groundHeight: () => 0, director, seed: 9,
    getDay: () => 1,
    lootGate: (bundle, placeId) => {
      order.push('gate');
      gateCalls.push({ ...bundle });
      if (fullFirst) {
        fullFirst = false;
        leftoverStore[placeId] = { ...bundle };
        return { added: {}, leftover: { ...bundle } };
      }
      delete leftoverStore[placeId];
      return { added: { ...bundle }, leftover: {} };
    },
    getLeftover: (placeId) => leftoverStore[placeId] || null,
    onEvent,
  });

  ok(searchOnce(loot, place), 'first search completes');
  const searched = events.filter((e) => e.type === 'loot:searched');
  const found = events.filter((e) => e.type === 'loot:found');
  eq(searched.length, 1, 'loot:searched fires once, not twice');
  eq(found.length, 1, 'loot:found fires once, not twice');
  eq(events.filter((e) => e.type === 'loot:pack-full').length, 1, 'pack-full fires once');
  ok(order.indexOf('gate') < order.indexOf('event:loot:searched'),
    'capacity gate runs before loot:searched');
  ok(order.indexOf('gate') < order.indexOf('event:loot:found'),
    'capacity gate runs before loot:found');
  eq(searched[0].payload.noiseRadius, 17, 'loot:searched carries noiseRadius');
  eq(searched[0].payload.added, {}, 'searched payload carries gated added');
  eq(searched[0].payload.leftover, gateCalls[0], 'searched payload carries leftover');
  eq(searched[0].payload.packFull, true, 'searched payload marks pack full');
  eq(searched[0].payload.bundle, gateCalls[0], 'event bundle matches gated bundle');
  eq(found[0].payload.leftover, gateCalls[0], 'found payload carries leftover');
  eq(found[0].payload.packFull, true, 'found payload marks pack full');
  eq(loot.places()[0].empty, false, 'node stays searchable while leftover remains');
  const firstFound = loot.takeFound();
  eq(firstFound.lockpick, 1, 'guaranteed lockpick on the first search');
  eq(firstFound.packFull, true, 'first search reports pack full');

  // Return trip: collect the leftover; no fresh theme roll, no lockpick farm.
  const eventsBefore = events.length;
  ok(searchOnce(loot, place), 'leftover re-search completes');
  eq(gateCalls.length, 2, 'gate called on leftover re-search');
  eq(gateCalls[1], gateCalls[0], 'leftover re-search gates the stored leftover, not a fresh roll');
  const secondFound = loot.takeFound();
  eq(secondFound.bundle, gateCalls[0], 'leftover re-search keeps the leftover bundle');
  eq(secondFound.label, 'leftover haul', 'leftover label is not overwritten by theme');
  ok(!secondFound.lockpick, 'leftover re-search does not roll another lockpick');
  eq(events.length, eventsBefore, 'leftover re-search emits no duplicate search events');
  eq(loot.places()[0].empty, true, 'node empties once leftover is collected');
}

// ---- 2. director-only event sink still receives events once ----------------
{
  const place = { id: 'shed:1', kind: 'shed', x: 50, y: 50, access: 'ground', noiseRadius: 14 };
  const order = [];
  const events = [];
  const director = createLootDirector({
    seed: 4, places: [place], day: 1, tables: NO_JACKPOT_TABLES,
    onEvent: (type, payload) => { order.push('event:' + type); events.push({ type, payload }); },
  });
  const loot = createScavenge({
    scene: new THREE.Scene(), groundHeight: () => 0, director, seed: 4,
    getDay: () => 1,
    lootGate: (bundle) => { order.push('gate'); return { added: { ...bundle }, leftover: {} }; },
  });
  ok(searchOnce(loot, place), 'search completes with director-only sink');
  eq(events.filter((e) => e.type === 'loot:searched').length, 1, 'director sink gets one loot:searched');
  eq(events.filter((e) => e.type === 'loot:found').length, 1, 'director sink gets one loot:found');
  ok(order.indexOf('gate') < order.indexOf('event:loot:searched'),
    'director-only events also wait for the gate');
  eq(events.find((e) => e.type === 'loot:searched').payload.noiseRadius, 14,
    'director-only loot:searched carries noiseRadius');
}

// ---- 3. early lockpick only near spawn or when guaranteed ------------------
{
  const placeId = 'house:early';
  let seed = null;
  let roll = 0;
  for (let s = 1; s < 50000 && seed === null; s++) {
    const v = makeRng(hash32('lockpick', s, placeId, 1)).next();
    if (v > 0.12 && v < 0.35) { seed = s; roll = v; }
  }
  ok(seed !== null, `found a seed with lockpick roll between 0.12 and 0.35 (${roll.toFixed(3)})`);
  const run = (x, y, guaranteeLockpick) => {
    const place = {
      id: placeId, kind: 'house', x, y, access: 'ground',
      lootTheme: 'cupboard', guaranteeLockpick,
    };
    const director = createLootDirector({
      seed, places: [place], day: 1, tables: NO_JACKPOT_TABLES,
    });
    const loot = createScavenge({
      scene: new THREE.Scene(), groundHeight: () => 0, director, seed,
      getDay: () => 1,
      lootGate: (bundle) => ({ added: { ...bundle }, leftover: {} }),
    });
    ok(searchOnce(loot, place), 'lockpick test search completes');
    return loot.takeFound();
  };
  const near = run(START_1295.x + 10, START_1295.y, false);
  eq(near.lockpick, 1, 'house within 220 m of spawn gets the early lockpick chance');
  const far = run(2000, -2000, false);
  ok(!far.lockpick, 'far house does not get the early lockpick bonus');
  const guaranteed = run(2000, -2000, true);
  eq(guaranteed.lockpick, 1, 'guaranteeLockpick still applies far from spawn');
}

// ---- 4. broadcast expiry is exact ------------------------------------------
{
  const places = [{ id: 'p1', kind: 'container', x: 0, y: 0, access: 'ground' }];
  const d1 = createLootDirector({ seed: 5, places, day: 1 });
  const r1 = d1.startBroadcast(1);
  eq(r1.ok, true, 'broadcast starts');
  eq(r1.broadcast.expiresDay, 1, 'days:1 expires on the same day');
  ok(d1.currentBroadcast(1), 'active on day 1');
  eq(d1.currentBroadcast(2), null, 'inactive on day 2');
  d1.onDawn(2);
  eq(d1.currentBroadcast(2), null, 'cleared at dawn day 2');

  const d2 = createLootDirector({ seed: 5, places, day: 1, tables: { broadcast: { days: 2 } } });
  const r2 = d2.startBroadcast(1);
  eq(r2.broadcast.expiresDay, 2, 'days:2 expires on day 2');
  ok(d2.currentBroadcast(1), 'active day 1');
  ok(d2.currentBroadcast(2), 'active day 2');
  eq(d2.currentBroadcast(3), null, 'inactive day 3');
}

// ---- 5. direct director search includes noiseRadius ------------------------
{
  const events = [];
  const d = createLootDirector({
    seed: 3, places: [{ id: 'p', kind: 'shed', x: 0, y: 0, noiseRadius: 23 }], day: 1,
    tables: NO_JACKPOT_TABLES,
    onEvent: (type, payload) => events.push({ type, payload }),
  });
  const res = d.search('p', { day: 1 });
  ok(res.ok, 'direct search succeeds');
  const searched = events.find((e) => e.type === 'loot:searched');
  ok(searched && searched.payload.noiseRadius === 23, 'director loot:searched carries noiseRadius');
}

// ---- 6. legacy no-director path gates before events and carries noise ------
{
  const place = { id: 'legacy:1', kind: 'crate', x: 0, y: 0, access: 'ground', noiseRadius: 19 };
  const order = [];
  const events = [];
  const loot = createScavenge({
    scene: new THREE.Scene(), groundHeight: () => 0, places: [place], seed: 2,
    getDay: () => 1,
    lootGate: (bundle) => { order.push('gate'); return { added: { ...bundle }, leftover: {} }; },
    onEvent: (type, payload) => { order.push('event:' + type); events.push({ type, payload }); },
  });
  ok(searchOnce(loot, place), 'legacy search completes');
  const searched = events.find((e) => e.type === 'loot:searched');
  ok(searched, 'legacy loot:searched emitted');
  eq(searched.payload.noiseRadius, 19, 'legacy loot:searched carries noiseRadius');
  eq(searched.payload.packFull, false, 'legacy searched payload carries packFull');
  ok(order.indexOf('gate') < order.indexOf('event:loot:searched'),
    'legacy gate runs before events');
}

console.log(`loot_flow_test: ${n} checks passed`);
