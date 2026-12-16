// Model id / slot wiring: new spec ids in MODEL_IDS, tier variants, soft-fail
// loading, base pieces (beacon, board_rack, barricade), house stand-in swaps
// and night raid actor models. Run by tests/test_model_slots.py (pytest).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  MODEL_IDS, createModelPack, modelPath, modelVariantPath,
} from '../../web/model_pack.js';
import {
  EXPECTED_GLB_NODE_NAMES, createBaseHouseSite, staticCollisionRects,
} from '../../web/base_house_site.js';
import { createNightRaid } from '../../web/night_raid.js';
import { createBaseSystem } from '../../web/base.js';

const ROOT = new URL('../../', import.meta.url);

// ---- 1. MODEL_IDS covers every new spec id --------------------------------
const NEW_IDS = {
  base: { beacon: 'base-beacon', board_rack: 'base-board-rack', barricade: 'base-barricade' },
  weapons: {
    skateboard: 'weapon-skateboard', crowbar: 'weapon-crowbar', hammer_claw: 'weapon-hammer-claw',
    hatchet: 'weapon-hatchet', kitchen_knife: 'weapon-kitchen-knife', bat: 'weapon-bat',
    rifle: 'weapon-rifle',
  },
  tools: {
    wrench_adjustable: 'tool-wrench-adjustable', flashlight: 'tool-flashlight',
    multi_tool: 'tool-multi-tool', duct_tape: 'tool-duct-tape', rope_coiled: 'tool-rope-coiled',
  },
  raiders: { night: 'raider-night', nightB: 'raider-night-b', nightC: 'raider-night-c' },
  nightProps: {
    floodlight: 'prop-floodlight', sandbag_stack: 'prop-sandbag-stack',
    wood_crate: 'prop-wood-crate', steel_drum: 'prop-steel-drum',
    tarped_crate: 'prop-tarped-crate', board_stack: 'prop-board-stack',
    planter_box: 'prop-planter-box',
  },
};
for (const [group, entries] of Object.entries(NEW_IDS)) {
  for (const [slot, id] of Object.entries(entries)) {
    assert.equal(MODEL_IDS[group][slot], id, `MODEL_IDS.${group}.${slot}`);
    const spec = new URL(`models/specs/${id}.md`, ROOT);
    assert.ok(fs.existsSync(spec), `spec exists for ${id}`);
  }
}
assert.equal(MODEL_IDS.items.skateboard, 'skateboard', 'ride skateboard item id');
assert.equal(MODEL_IDS.raiderNight, 'raider-night');
assert.equal(modelPath('base-beacon'), 'models/base-beacon/base-beacon.glb');
assert.equal(modelVariantPath('base-barricade', 2), 'models/base-barricade/base-barricade-t2.glb');
console.log('PASS MODEL_IDS: 24 new spec ids wired (3 base, 12 weapons/tools, 3 raiders, 7 night props)');

// ---- 2. Model pack soft-fail + tier variants -------------------------------
const manifest = {
  models: [
    { id: 'base-beacon', file: 'base-beacon/base-beacon.glb', bytes: 1 },
    {
      id: 'base-barricade', file: 'base-barricade/base-barricade.glb', bytes: 1,
      variants: [
        { tier: 2, file: 'base-barricade/base-barricade-t2.glb', bytes: 1 },
        { tier: 3, file: 'base-barricade/base-barricade-t3.glb', bytes: 1 },
      ],
    },
  ],
};
const calls = [];
const okLoader = {
  async loadAsync(url) {
    calls.push(url);
    const scene = new THREE.Group();
    scene.name = 'root:' + url;
    return { scene, animations: [] };
  },
};
const okFetch = async () => ({ ok: true, json: async () => manifest });
const pack = createModelPack({ loader: okLoader, fetch: okFetch });
const beacon = await pack.load('base-beacon');
assert.ok(beacon && beacon.scene, 'listed base-beacon loads');
assert.equal(pack.peek('base-beacon').name, 'root:models/base-beacon/base-beacon.glb');
assert.equal(await pack.load('weapon-crowbar'), null, 'unlisted id fails soft');
assert.equal(await pack.loadTier('weapon-crowbar', 2), null, 'unlisted id variant fails soft');
assert.ok(await pack.loadTier('base-barricade', 2), 'listed tier 2 variant loads');
assert.equal(pack.peekTier('base-barricade', 2).userData.rswModelTier, 2);
assert.ok(await pack.loadTier('base-barricade', 3), 'listed tier 3 variant loads');
assert.equal(await pack.loadTier('base-barricade', 4), null, 'missing tier variant fails soft');
assert.equal(pack.report().failed.length, 0);

const brokenPack = createModelPack({
  loader: { async loadAsync() { throw new Error('bad glb'); } },
  fetch: okFetch,
});
assert.equal(await brokenPack.load('base-beacon'), null, 'broken GLB fails soft');
assert.ok(brokenPack.report().failed.some((f) => f.id === 'base-beacon'));

const directCalls = [];
const directPack = createModelPack({
  loader: { async loadAsync(url) { directCalls.push(url); return { scene: new THREE.Group(), animations: [] }; } },
  fetch: async () => ({ ok: false }),
});
assert.ok(await directPack.load('base-beacon'), 'missing manifest probes direct path');
assert.ok(await directPack.loadTier('base-barricade', 2), 'missing manifest probes variant path');
assert.ok(directCalls.includes('models/base-barricade/base-barricade-t2.glb'));
console.log('PASS model pack: listed loads, tier variants load, absent/broken/missing-manifest fail soft');

// ---- 3. Base pieces beacon + barricade are buildable -----------------------
const sitesData = {
  sites: [{
    id: 'test-lot', name: 'Test lot', centre_m: [8, 8], origin_m: [0, 0], size_m: [16, 16],
    polygon_m: [[0, 0], [16, 0], [16, 16], [0, 16]],
  }],
};
const piecesData = JSON.parse(fs.readFileSync(new URL('data/game/base_pieces.json', ROOT), 'utf8'));
const pieceTypes = new Set(piecesData.pieces.map((p) => p.type));
assert.ok(pieceTypes.has('beacon'), 'base_pieces.json has beacon');
assert.ok(pieceTypes.has('barricade'), 'base_pieces.json has barricade');
const pieceCalls = [];
const base = createBaseSystem({
  THREE, scene: new THREE.Scene(), sampleGround: () => 0,
  sitesData, piecesData, siteId: 'test-lot',
  pieceModel: (type, piece) => {
    pieceCalls.push({ type, tier: piece.tier });
    if (type === 'barricade' && piece.tier === 2) {
      const g = new THREE.Group(); g.name = 'barricade-t2-model';
      g.add(new THREE.Mesh(new THREE.BoxGeometry(2, 1.2, 0.4), new THREE.MeshBasicMaterial()));
      return g;
    }
    return null;
  },
});
assert.equal(await base.ready, true, 'base data loads');
assert.ok(base.listTypes().some((r) => r.type === 'beacon'), 'beacon is a buildable type');
assert.ok(base.listTypes().some((r) => r.type === 'barricade'), 'barricade is a buildable type');
base.enter();
const beaconPlace = base.tryPlace('beacon', [1, 1], 0);
assert.equal(beaconPlace.ok, true, 'beacon places: ' + beaconPlace.message);
const barrPlace = base.tryPlace('barricade', [4, 1], 0);
assert.equal(barrPlace.ok, true, 'barricade places: ' + barrPlace.message);
const cols = base.getCollisionRects();
assert.ok(cols.some((c) => c.type === 'beacon' && c.solid), 'beacon collides');
assert.ok(cols.some((c) => c.type === 'barricade' && c.solid), 'barricade collides');
const barrIdx = base.listPieces().findIndex((p) => p.type === 'barricade');
const up = base.upgradePiece(barrIdx, 2);
assert.equal(up.ok, true, 'barricade upgrades to tier 2');
assert.ok(pieceCalls.some((c) => c.type === 'barricade' && c.tier === 2), 'pieceModel receives tier');
// Beacon uses 4 old-builder materials; the tier 2 barricade is 1 model group.
assert.equal(base.getMeshCount(), 5, 'tier 2 barricade model is drawn');
console.log('PASS base pieces: beacon and barricade build, collide, upgrade and pass tier to pieceModel');

// ---- 4. House board rack + barricade stand-ins swap to GLB templates -------
function mockTemplate(name, sx, sy, sz) {
  const g = new THREE.Group();
  g.name = name;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), new THREE.MeshBasicMaterial());
  mesh.name = name + '_mesh';
  g.add(mesh);
  return g;
}
const houseState = {
  openings: {
    front_door: { tier: 2, hp: 160 },
    front_window_1: { tier: 1, hp: 60 },
    front_window_2: { tier: 3, hp: 170 },
  },
};
const plainHouse = createBaseHouseSite({ THREE, scene: new THREE.Scene(), state: houseState });
const plainCols = JSON.stringify(plainHouse.getColliders());
assert.equal(plainHouse.pieceModelSources().boardRack, 'stand-in');
assert.equal(plainHouse.pieceModelSources().barricades[1], 'stand-in');
assert.equal(plainHouse.useBoardRackTemplate(null), false);
assert.equal(plainHouse.useBarricadeTemplate(4, mockTemplate('bad', 1, 1, 1)), false);

const rackTpl = mockTemplate('BaseBoardRack_Root', 1, 1.2, 1);
const barrTpls = {
  1: mockTemplate('BaseBarricade_Root_t1', 2, 1.2, 0.4),
  2: mockTemplate('BaseBarricade_Root_t2', 2, 1.2, 0.4),
  3: mockTemplate('BaseBarricade_Root_t3', 2, 1.2, 0.4),
};
const house = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), state: houseState,
  boardRackTemplate: rackTpl, barricadeTemplates: barrTpls,
});
assert.equal(JSON.stringify(house.getColliders()), plainCols, 'colliders unchanged by piece templates');
const rackGroup = house.root.getObjectByName('board_rack');
assert.ok(rackGroup, 'board_rack node stays');
assert.ok(rackGroup.getObjectByName('BaseBoardRack_Root'), 'board rack GLB swapped in');
const src = house.pieceModelSources();
assert.equal(src.boardRack, 'new:base-board-rack');
assert.equal(src.barricades[1], 'new:base-barricade');
assert.equal(src.barricades[2], 'new:base-barricade-t2');
assert.equal(src.barricades[3], 'new:base-barricade-t3');
const doorGroup = house.root.getObjectByName('barricade_front_door');
assert.equal(doorGroup.getObjectByName('barricade_model_front_door_t2').visible, true, 'tier 2 panel shown');
assert.equal(doorGroup.getObjectByName('barricade_model_front_door_t1').visible, false);
assert.equal(doorGroup.getObjectByName('barricade_model_front_door_t3').visible, false);
assert.equal(house.root.getObjectByName('barricade_front_window_1').getObjectByName('barricade_model_front_window_1_t1').visible, true);
assert.equal(house.root.getObjectByName('barricade_front_window_2').getObjectByName('barricade_model_front_window_2_t3').visible, true);
for (const child of doorGroup.children) {
  if (!String(child.name).startsWith('barricade_model_')) assert.equal(child.visible, false, 'stand-in tier hidden when model present');
}
// Late template swap and node-name contract stay intact.
const late = createBaseHouseSite({ THREE, scene: new THREE.Scene(), state: houseState });
assert.equal(late.useBoardRackTemplate(rackTpl), true);
assert.equal(late.useBarricadeTemplate(2, barrTpls[2]), true);
assert.equal(late.pieceModelSources().boardRack, 'new:base-board-rack');
assert.equal(late.pieceModelSources().barricades[2], 'new:base-barricade-t2');
assert.equal(late.pieceModelSources().barricades[1], 'stand-in');
const names = new Set();
late.root.traverse((o) => { if (o && o.name) names.add(o.name); });
for (const n of EXPECTED_GLB_NODE_NAMES) assert.ok(names.has(n), 'node name kept: ' + n);
assert.equal(JSON.stringify(staticCollisionRects()).length > 0, true);
console.log('PASS house pieces: board rack and barricade tiers swap in, stand-ins fall back, colliders unchanged');

// ---- 5. Night raid actor models with placeholder fallback ------------------
const site = {
  id: 'test-lot', centre_m: [8, 8],
  polygon_m: [[0, 0], [16, 0], [16, 16], [0, 16]],
};
const fence = {
  index: 0, type: 'fence', hp: 80, maxHp: 80, tier: 1,
  footprint: { cx: 8, cy: 8, hw: 1, hd: 0.15 },
};
const raiderTpl = mockTemplate('RaiderNightA_Root', 0.6, 1.8, 0.4);
const raidScene = new THREE.Scene();
const raid = createNightRaid({
  THREE, scene: raidScene,
  getPieces: () => [fence],
  footprintOf: (p) => p.footprint,
  getSite: () => site,
  getClaimedSiteId: () => site.id,
  actorModel: (index) => (index === 0 ? raiderTpl : null),
  onBanner: () => {},
});
assert.equal(raid.start(2, { wave: 2, hitDamage: 1, interval: 2.5 }), true, 'raid starts');
assert.equal(raid.group.children.length, 2);
const actor0 = raid.group.getObjectByName('night-raider-0');
const actor1 = raid.group.getObjectByName('night-raider-1');
assert.ok(actor0.getObjectByName('RaiderNightA_Root'), 'raider A GLB used for actor 0');
assert.equal(actor1.getObjectByName('RaiderNightA_Root'), undefined, 'actor 1 keeps placeholder');
assert.ok(actor1.children.length > 5, 'placeholder figure built when model absent');
for (let i = 0; i < 20; i++) raid.update(0.05);
raid.clear();
assert.equal(raid.group.children.length, 0, 'raid clear removes actors');
assert.ok(raiderTpl.getObjectByName('RaiderNightA_Root_mesh'), 'shared template geometry kept after clear');
const throwRaid = createNightRaid({
  THREE, scene: new THREE.Scene(),
  getPieces: () => [fence], footprintOf: (p) => p.footprint,
  getSite: () => site, getClaimedSiteId: () => site.id,
  actorModel: () => { throw new Error('bad template'); },
  onBanner: () => {},
});
assert.equal(throwRaid.start(2, { wave: 1, hitDamage: 1, interval: 2.5 }), true, 'throwing actorModel falls back');
assert.ok(throwRaid.group.getObjectByName('night-raider-0').children.length > 5);
throwRaid.clear();
console.log('PASS night raid actors: GLB template used when present, placeholder fallback, clear safe');
console.log('PASS model slots test: all new model ids and slots wired');
