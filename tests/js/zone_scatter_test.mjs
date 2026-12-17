// Lane 2 Layout A zone density + scatter: sanitizer, density, consumer.
// Run: node tests/js/zone_scatter_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  ZONES, REF_ONLY, zoneFor, sanitizeScatter, densityReport,
  nearestPlacements, createZoneScatterConsumer, ACTIVE_CAP,
} from '../../web/zone_scatter.js';

const doc = JSON.parse(readFileSync(
  new URL('../../data/game/zone_scatter.json', import.meta.url), 'utf8'));
const manifest = JSON.parse(readFileSync(
  new URL('../../models/manifest.json', import.meta.url), 'utf8'));
const modeled = manifest.models.map(m => m.id);

const clean = sanitizeScatter(doc, modeled);
assert.equal(clean.rejected.length, 0,
  `real data sanitizes clean: ${JSON.stringify(clean.rejected.slice(0, 3))}`);
assert.equal(clean.placements.length, 900);
for (const z of ZONES) {
  assert.ok(clean.counts[z.id] > 50 && clean.counts[z.id] <= z.cap, z.id);
  assert.ok(z.pool.every(([m]) => modeled.includes(m) && !REF_ONLY.includes(m)),
    `${z.id} pool new-assets-only`);
}
assert.equal(zoneFor(26, -630), 'homestead');
assert.equal(zoneFor(2352, -2518), 'strip-downtown');
assert.equal(zoneFor(5000, -1000), 'lake-shallows');
assert.equal(zoneFor(0, 1000), 'north-woods');
assert.equal(zoneFor(1000, -1750), 'farm-belt');
assert.ok(densityReport(clean.placements).every(r => r.fill > 0.5));

// Sanitizer rejects ref-only / unmodeled / wrong-zone / keep-clear, never throws.
const dirty = sanitizeScatter({
  frame: 'town.json scene metres',
  placements: [
    { id: 'a', zone: 'homestead', modelId: 'town-hall', anchor: [500, -500], yaw_deg: 0 },
    { id: 'b', zone: 'homestead', modelId: 'not-a-model', anchor: [500, -500], yaw_deg: 0 },
    { id: 'c', zone: 'strip-downtown', modelId: 'loot-crate', anchor: [500, -500], yaw_deg: 0 },
    { id: 'd', zone: 'homestead', modelId: 'loot-crate', anchor: [30, -635], yaw_deg: 0 },
    { id: 'e', zone: 'homestead', modelId: 'loot-crate', anchor: [500, -500], yaw_deg: 0 },
    { id: 'e', zone: 'homestead', modelId: 'loot-crate', anchor: [600, -500], yaw_deg: 0 },
    null, {},
  ],
}, modeled);
assert.deepEqual(dirty.placements.map(p => p.id), ['e']);
assert.ok(dirty.rejected.length >= 6);
assert.equal(sanitizeScatter(null).placements.length, 0);
assert.equal(sanitizeScatter({ frame: 'UTM metres', placements: [] }).rejected[0].reason,
  'wrong-frame');

// Active set: nearest-first, radius + cap honoured (downtown is dense).
const near = nearestPlacements(clean.placements, 2352, -2518);
assert.ok(near.length > 10 && near.length <= ACTIVE_CAP);
assert.ok(near.every(p => Math.hypot(p.anchor[0] - 2352, p.anchor[1] + 2518) <= 260));

// Consumer clones only modeled templates near the player, drops far ones.
const scene = new THREE.Scene();
const tpl = new THREE.Group();
tpl.add(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1),
  new THREE.MeshStandardMaterial()));
const consumer = createZoneScatterConsumer({
  scene, data: doc, modeledIds: modeled,
  groundHeight: () => 3,
  modelPack: { peek: id => (modeled.includes(id) ? tpl : null),
               ensure: async () => {} },
});
assert.ok(consumer.update({ x: 2352, y: -2518 }) > 10);
assert.ok(consumer.debug().active <= ACTIVE_CAP);
assert.ok(scene.children.some(o => o.name === 'zone-scatter'));
consumer.update({ x: -4000, y: 8000 }); // far away: active set empties
assert.equal(consumer.debug().active, 0);
consumer.setVisible(false);
assert.equal(consumer.update({ x: 2352, y: -2518 }), 0);
consumer.dispose();
console.log('zone_scatter PASS', JSON.stringify(clean.counts));
