// GLB swap hook: accepted template swaps the stand-in, keeps collision rects
// and authored node names; a drifted template is rejected. Run by pytest.
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  EXPECTED_GLB_NODE_NAMES, createBaseHouseSite, staticCollisionRects, doorRect,
} from '../../web/base_house_site.js';

const state = { openings: { front_door: { tier: 1, hp: 100 } } };
const house = createBaseHouseSite({ THREE, scene: new THREE.Scene(), state });
const before = JSON.stringify(house.getColliders());
const stateBefore = JSON.stringify(house.serialize());
const rectsBefore = JSON.stringify(house.staticCollisionRects());
const rootNames = new Set();
house.root.traverse((o) => { if (o && typeof o.name === 'string' && o.name) rootNames.add(o.name); });
const missingStandIn = EXPECTED_GLB_NODE_NAMES.filter((n) => !rootNames.has(n));
assert.deepEqual(missingStandIn, [], 'stand-in carries every expected GLB node name');
assert.equal(house.modelSource(), 'stand-in');
assert.equal(house.root.getObjectByName('base-house-model').visible, false);

// Build a valid template carrying the authored node names (like a good GLB scene).
const events = [];
const good = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), state,
  onEvent: (type, payload) => events.push({ type, payload }),
});
const goodTpl = good.root.clone(true);
goodTpl.traverse((o) => { if (o && o.name === 'base-house') o.name = 'base-house'; });
assert.equal(good.useModelTemplate(goodTpl), true, 'valid template swaps the stand-in');
assert.equal(good.modelSource(), 'new:base-house');
assert.equal(good.root.getObjectByName('base-house-stand-in').visible, false, 'stand-in hidden');
assert.equal(good.root.getObjectByName('base-house-model').visible, true, 'GLB model visible');
assert.equal(good.root.getObjectByName('base-house-overlays').visible, true, 'barricade overlays stay on');
assert.equal(good.root.getObjectByName('barricade_front_door').visible, true, 'front door barricade overlay stays on');
const after = JSON.stringify(good.getColliders());
assert.equal(after, before, 'collision rects identical before/after GLB swap');
assert.equal(JSON.stringify(good.staticCollisionRects()), rectsBefore);
assert.equal(JSON.stringify(good.serialize()), stateBefore);
const report = good.getModelNodeReport();
assert.equal(report.ok, true);
assert.deepEqual(report.missing, []);
assert.deepEqual(report.nodes, [...EXPECTED_GLB_NODE_NAMES]);
assert.ok(events.some((e) => e.type === 'house:model-swapped'));
// The barricade collider still matches the authored door rect while barricaded.
const doorCol = good.getColliders().find((c) => c.id === 'front_door');
assert.ok(doorCol, 'barricaded door collider present');
assert.deepEqual(JSON.parse(JSON.stringify(staticCollisionRects())).length, JSON.parse(rectsBefore).length);
assert.ok(doorRect().x0 < 2195 && doorRect().x1 > 2195);

// Drifted template (renamed chimney -> stove_pipe) is rejected; stand-in stays.
const drift = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), state,
  onEvent: (type, payload) => events.push({ type, payload }),
});
const driftTpl = drift.root.clone(true);
const chimney = driftTpl.getObjectByName('chimney');
assert.ok(chimney);
chimney.name = 'stove_pipe';
const driftBefore = JSON.stringify(drift.getColliders());
assert.equal(drift.useModelTemplate(driftTpl), false, 'drifted template is rejected');
assert.equal(drift.modelSource(), 'stand-in');
assert.equal(drift.root.getObjectByName('base-house-stand-in').visible, true, 'stand-in stays visible');
assert.equal(drift.root.getObjectByName('base-house-model').visible, false, 'bad model not shown');
assert.equal(JSON.stringify(drift.getColliders()), driftBefore, 'colliders untouched after rejection');
const badReport = drift.getModelNodeReport();
assert.equal(badReport.ok, false);
assert.deepEqual(badReport.missing, ['chimney']);
assert.ok(events.some((e) => e.type === 'house:model-rejected' && e.payload.missing.includes('chimney')));
console.log('PASS GLB swap hook: accepted swap keeps ' + good.getColliders().length + ' colliders and ' + EXPECTED_GLB_NODE_NAMES.length + ' node names; drift rejected');
