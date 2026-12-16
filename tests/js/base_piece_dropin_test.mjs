// Base-piece drop-in wiring: node contracts, GLB swap when present, stand-in
// fallback when absent, quiet direct load for unlisted folders, barricade tier
// variants and the base-house board rack / barricade hooks. Run by pytest.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  MODEL_IDS, createModelPack, modelPath, modelVariantPath,
} from '../../web/model_pack.js';
import {
  BASE_PIECE_NODE_NAMES, basePieceContractNodes, checkBasePieceContract,
  resolveBasePieceTemplate,
} from '../../web/base_piece_models.js';
import { createBaseSystem } from '../../web/base.js';
import { createBaseHouseSite } from '../../web/base_house_site.js';

const ROOT = new URL('../../', import.meta.url);
const piecesData = JSON.parse(fs.readFileSync(new URL('data/game/base_pieces.json', ROOT), 'utf8'));
const sitesData = {
  sites: [{
    id: 'test-lot', name: 'Test lot', centre_m: [8, 8], origin_m: [0, 0], size_m: [16, 16],
    polygon_m: [[0, 0], [16, 0], [16, 16], [0, 16]],
  }],
};
const BASE_SLOTS = [
  'campfire', 'bedroll', 'stash', 'fence', 'gate', 'workbench',
  'water_collector', 'garden_plot', 'beacon', 'board_rack', 'barricade',
];
const SLOT_IDS = BASE_SLOTS.map((slot) => [slot, MODEL_IDS.base[slot]]);
const ALL_IDS = SLOT_IDS.map(([, id]) => id);

// ---- 1. Every base slot has a spec-derived node contract -------------------
assert.equal(new Set(ALL_IDS).size, 11, '11 distinct base model ids');
for (const [slot, id] of SLOT_IDS) {
  assert.equal(MODEL_IDS.base[slot], id, `MODEL_IDS.base.${slot}`);
  const expected = basePieceContractNodes(id);
  assert.ok(Array.isArray(expected) && expected.length === 3, `contract for ${id}`);
  assert.ok(expected[0].endsWith('_Root'), `${id} root node name`);
  assert.ok(expected[1].endsWith('_Paint'), `${id} paint mesh name`);
  assert.ok(expected[2].endsWith('_ink'), `${id} ink mesh name`);
  assert.ok(fs.existsSync(new URL(`models/specs/${id}.md`, ROOT)), `spec exists for ${id}`);
}
assert.equal(modelPath('base-beacon'), 'models/base-beacon/base-beacon.glb');
assert.equal(modelVariantPath('base-barricade', 2), 'models/base-barricade/base-barricade-t2.glb');
assert.equal(modelVariantPath('base-barricade', 3), 'models/base-barricade/base-barricade-t3.glb');
console.log('PASS base contracts: 11 ids with root + Paint + ink node names and file slots');

// ---- helpers ---------------------------------------------------------------
// Conforming spec GLB scene: wrapper Scene -> <Prefix>_Root -> Paint + ink.
function contractScene(id, { legacy = false, drop = null } = {}) {
  const [rootName, paintName, inkName] = BASE_PIECE_NODE_NAMES[id];
  const scene = new THREE.Group();
  scene.name = 'Scene';
  const root = new THREE.Group();
  root.name = rootName;
  scene.add(root);
  if (!legacy) {
    const paint = new THREE.Mesh(new THREE.BoxGeometry(2, 1, 1), new THREE.MeshBasicMaterial());
    paint.name = paintName;
    const ink = new THREE.Mesh(new THREE.BoxGeometry(2, 1, 1), new THREE.MeshBasicMaterial());
    ink.name = inkName;
    for (const mesh of [paint, ink]) if (mesh.name !== drop) root.add(mesh);
  } else {
    // Pre-spec multi-material GLB: correct root, no merged Paint/ink nodes.
    for (let i = 0; i < 4; i++) {
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.5), new THREE.MeshBasicMaterial());
      mesh.name = `Legacy_${i}`;
      root.add(mesh);
    }
  }
  return scene;
}

function makeLoader(urls, { legacy = false } = {}) {
  return {
    async loadAsync(url) {
      urls.push(url);
      const m = /^models\/([a-z0-9-]+)\/\1(?:-t(\d+))?\.glb$/.exec(url);
      assert.ok(m, `unexpected model url ${url}`);
      return { scene: contractScene(m[1], { legacy }), animations: [] };
    },
  };
}

function manifestFor(ids, variants = {}) {
  return {
    models: ids.map((id) => ({
      id, file: `${id}/${id}.glb`, bytes: 1,
      ...(variants[id] ? { variants: variants[id] } : {}),
    })),
  };
}

const BARRICADE_VARIANTS = [
  { tier: 2, file: 'base-barricade/base-barricade-t2.glb', bytes: 1 },
  { tier: 3, file: 'base-barricade/base-barricade-t3.glb', bytes: 1 },
];

// ---- 2. Conforming contract check; legacy/drift is rejected ---------------
for (const id of ALL_IDS) {
  const ok = checkBasePieceContract(id, contractScene(id));
  assert.equal(ok.ok, true, `${id} conforming scene passes`);
  assert.deepEqual(ok.missing, []);
  const legacy = checkBasePieceContract(id, contractScene(id, { legacy: true }));
  assert.equal(legacy.ok, false, `${id} legacy scene fails contract`);
  const ink = BASE_PIECE_NODE_NAMES[id][2];
  assert.ok(legacy.missing.includes(ink), `${id} reports missing ${ink}`);
  const dropped = checkBasePieceContract(id, contractScene(id, { drop: ink }));
  assert.deepEqual(dropped.missing, [ink], `${id} reports one dropped node`);
}

// ---- 3. Present GLB replaces the stand-in for every base slot -------------
const presentUrls = [];
const presentManifest = manifestFor(ALL_IDS, { 'base-barricade': BARRICADE_VARIANTS });
const presentPack = createModelPack({
  loader: makeLoader(presentUrls),
  fetch: async () => ({ ok: true, json: async () => presentManifest }),
});
await presentPack.ensure(ALL_IDS);
await Promise.all([presentPack.loadTier('base-barricade', 2), presentPack.loadTier('base-barricade', 3)]);
assert.ok(presentUrls.includes(modelPath('base-gate')), 'listed base-gate GLB fetched');
assert.ok(presentUrls.includes(modelVariantPath('base-barricade', 2)), 'tier 2 variant fetched');
assert.equal(presentPack.report().failed.length, 0);

for (const [slot, id] of SLOT_IDS) {
  const tpl = resolveBasePieceTemplate({ modelPack: presentPack, id, tier: 1 });
  assert.ok(tpl, `${slot} picks up its GLB when present`);
  const base = createBaseSystem({
    THREE, scene: new THREE.Scene(), sampleGround: () => 0,
    sitesData, piecesData, siteId: 'test-lot',
    pieceModel: (type, piece) => (type === slot
      ? resolveBasePieceTemplate({ modelPack: presentPack, id, tier: piece.tier })
      : null),
  });
  assert.equal(await base.ready, true, `${slot} base ready`);
  base.enter();
  const placed = base.tryPlace(slot, [1, 1], 0);
  assert.equal(placed.ok, true, `${slot} places: ${placed.message}`);
  assert.equal(base.getMeshCount(), 1, `${slot} draws the GLB template, not the stand-in`);
  assert.equal(base.getDrawCalls(), 1, `${slot} one model group`);
}
// Tier 2 barricade resolves to the -t2 GLB.
const barrTpl2 = resolveBasePieceTemplate({ modelPack: presentPack, id: 'base-barricade', tier: 2 });
assert.ok(barrTpl2, 'tier 2 barricade template');
assert.equal(barrTpl2.userData.rswModelTier, 2, 'tier 2 variant used');
const tierBase = createBaseSystem({
  THREE, scene: new THREE.Scene(), sampleGround: () => 0,
  sitesData, piecesData, siteId: 'test-lot',
  pieceModel: (type, piece) => (type === 'barricade'
    ? resolveBasePieceTemplate({ modelPack: presentPack, id: MODEL_IDS.base.barricade, tier: piece.tier })
    : null),
});
assert.equal(await tierBase.ready, true);
tierBase.enter();
assert.equal(tierBase.tryPlace('barricade', [1, 1], 0).ok, true);
const barrIdx = tierBase.listPieces().findIndex((p) => p.type === 'barricade');
assert.equal(tierBase.upgradePiece(barrIdx, 2).ok, true, 'barricade upgrades to tier 2');
assert.equal(tierBase.getMeshCount(), 1, 'upgraded barricade still draws its GLB template');
console.log('PASS present: all 11 base ids pick up a conforming GLB instead of the stand-in');

// ---- 4. Absent GLB keeps the cheap stand-in --------------------------------
let absentLoaderCalls = 0;
const absentPack = createModelPack({
  loader: { async loadAsync() { absentLoaderCalls++; return null; } },
  fetch: async () => ({ ok: true, json: async () => ({ models: [] }) }),
});
await absentPack.ensure(ALL_IDS);
for (const [slot, id] of SLOT_IDS) {
  assert.equal(resolveBasePieceTemplate({ modelPack: absentPack, id, tier: 1 }), null,
    `${slot} absent -> null template`);
  const base = createBaseSystem({
    THREE, scene: new THREE.Scene(), sampleGround: () => 0,
    sitesData, piecesData, siteId: 'test-lot',
    pieceModel: (type, piece) => (type === slot
      ? resolveBasePieceTemplate({ modelPack: absentPack, id, tier: piece.tier })
      : null),
  });
  assert.equal(await base.ready, true);
  base.enter();
  const placed = base.tryPlace(slot, [1, 1], 0);
  assert.equal(placed.ok, true, `${slot} places with stand-in: ${placed.message}`);
  const draws = base.getDrawCalls();
  assert.ok(draws >= 1 && draws <= 5, `${slot} stand-in stays at <=5 merged draws (got ${draws})`);
  assert.equal(base.getMeshCount(), draws, `${slot} no model group children when absent`);
}
assert.equal(absentLoaderCalls, 0, 'unlisted ids make no loader call through ensure()');
console.log('PASS absent: all 11 base ids keep the merged stand-in (<=5 draws, no GLB fetch)');

// ---- 5. Drifted / legacy GLB is rejected, stand-in stays -------------------
const driftUrls = [];
const driftPack = createModelPack({
  loader: makeLoader(driftUrls, { legacy: true }),
  fetch: async () => ({ ok: true, json: async () => manifestFor(ALL_IDS) }),
});
await driftPack.ensure(ALL_IDS);
for (const [slot, id] of SLOT_IDS) {
  assert.equal(resolveBasePieceTemplate({ modelPack: driftPack, id, tier: 1 }), null,
    `${slot} drifted GLB rejected`);
  const warning = driftPack.report().warnings.find((w) => w.id === id);
  assert.ok(warning, `${slot} drift warning recorded`);
  const paint = BASE_PIECE_NODE_NAMES[id][1];
  const ink = BASE_PIECE_NODE_NAMES[id][2];
  const text = warning.warnings.join(' ');
  assert.ok(text.includes(paint) && text.includes(ink), `${slot} names the missing contract nodes`);
}
console.log('PASS drift: legacy/missing-node GLBs are rejected and warned; stand-in stays');

// ---- 6. Unlisted drop-in folder loads directly and quietly -----------------
for (const [slot, id] of SLOT_IDS) {
  const directUrls = [];
  const pack = createModelPack({
    loader: makeLoader(directUrls),
    fetch: async () => ({ ok: true, json: async () => ({ models: [] }) }),
  });
  await pack.ensure([id]);
  assert.equal(pack.has(id), false, `${slot} not loaded from an empty manifest`);
  const gltf = await pack.loadDirect(id);
  assert.ok(gltf, `${slot} direct drop-in GLB loads`);
  assert.equal(pack.has(id), true, `${slot} direct GLB cached in pack`);
  assert.deepEqual(directUrls, [modelPath(id)], `${slot} canonical path probed once`);
  assert.ok(resolveBasePieceTemplate({ modelPack: pack, id, tier: 1 }), `${slot} resolver uses direct GLB`);
  assert.equal(pack.report().failed.length, 0, `${slot} direct success adds no failed entry`);
}
// Missing direct file is a quiet one-time miss.
let missCalls = 0;
const missPack = createModelPack({
  loader: { async loadAsync() { missCalls++; throw new Error('404'); } },
  fetch: async () => ({ ok: true, json: async () => ({ models: [] }) }),
});
await missPack.ensure(['base-beacon']);
assert.equal(await missPack.loadDirect('base-beacon'), null, 'missing direct GLB returns null');
assert.equal(await missPack.loadDirect('base-beacon'), null, 'second direct call is cached');
assert.equal(missCalls, 1, 'missing direct GLB is fetched only once');
assert.equal(missPack.report().failed.length, 0, 'quiet direct miss is not a failed model');
assert.ok(missPack.report().directMissed.includes('base-beacon'), 'direct miss recorded');
assert.equal(resolveBasePieceTemplate({ modelPack: missPack, id: 'base-beacon', tier: 1 }), null);

// Barricade tier files also load directly when the folder is unlisted.
const directBarrUrls = [];
const directBarrPack = createModelPack({
  loader: makeLoader(directBarrUrls),
  fetch: async () => ({ ok: true, json: async () => ({ models: [] }) }),
});
assert.ok(await directBarrPack.loadDirect('base-barricade'), 'barricade tier 1 direct');
assert.ok(await directBarrPack.loadTierDirect('base-barricade', 2), 'barricade tier 2 direct');
assert.ok(await directBarrPack.loadTierDirect('base-barricade', 3), 'barricade tier 3 direct');
assert.ok(directBarrUrls.includes(modelVariantPath('base-barricade', 3)), 'tier 3 URL requested');
console.log('PASS direct load: unlisted base GLBs and barricade tiers load; misses stay quiet');

// ---- 7. House stand-ins swap when contract templates resolve ---------------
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
const swappedHouse = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), state: houseState,
  boardRackTemplate: resolveBasePieceTemplate({ modelPack: presentPack, id: MODEL_IDS.base.board_rack }),
  barricadeTemplates: {
    1: resolveBasePieceTemplate({ modelPack: presentPack, id: MODEL_IDS.base.barricade, tier: 1 }),
    2: resolveBasePieceTemplate({ modelPack: presentPack, id: MODEL_IDS.base.barricade, tier: 2, allowBaseFallback: false }),
    3: resolveBasePieceTemplate({ modelPack: presentPack, id: MODEL_IDS.base.barricade, tier: 3, allowBaseFallback: false }),
  },
});
const sources = swappedHouse.pieceModelSources();
assert.equal(sources.boardRack, 'new:base-board-rack', 'house board rack swaps in');
assert.equal(sources.barricades[1], 'new:base-barricade', 'house barricade tier 1');
assert.equal(sources.barricades[2], 'new:base-barricade-t2', 'house barricade tier 2');
assert.equal(sources.barricades[3], 'new:base-barricade-t3', 'house barricade tier 3');
assert.equal(JSON.stringify(swappedHouse.getColliders()), plainCols, 'colliders unchanged by swap');
// Absent pack resolves null -> house stand-ins stay.
assert.equal(resolveBasePieceTemplate({ modelPack: absentPack, id: MODEL_IDS.base.board_rack }), null);
assert.equal(resolveBasePieceTemplate({ modelPack: absentPack, id: MODEL_IDS.base.barricade, tier: 1 }), null);
console.log('PASS house hooks: board rack and barricade tiers swap when present, stand-ins stay collider-safe');
console.log('PASS base piece drop-in test');
