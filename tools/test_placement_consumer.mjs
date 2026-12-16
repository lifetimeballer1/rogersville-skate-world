// Headless tests for web/placement_consumer.js against the real
// data/game/placement.json. Run: node tools/test_placement_consumer.mjs
import { readFileSync } from 'node:fs';
import * as THREE from '../web/three.module.js';
import {
  sanitizePlacementData, carColliderPts, createPlacementConsumer, BASE_LOT,
} from '../web/placement_consumer.js';
import { createGroundAuthority } from '../web/ground_authority.js';

let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

const doc = JSON.parse(readFileSync(new URL('../data/game/placement.json', import.meta.url), 'utf8'));
const clean = sanitizePlacementData(doc);
ok(clean.rejected.length === 0, `real data sanitizes clean (${clean.rejected.length} rejected)`);
ok(clean.signs.length === doc.summary.street_signs &&
   clean.cars.length === doc.summary.parked_cars &&
   clean.aprons.length === doc.summary.driveway_aprons,
  `counts match summary ${JSON.stringify(doc.summary)}`);
ok(clean.cars.length > 100 && clean.signs.length > 100 && clean.aprons.length > 200,
  'sparse but present town-wide');
for (const rows of [clean.signs, clean.cars, clean.aprons]) {
  ok(rows.every(r => Math.hypot(r.anchor[0] - BASE_LOT.x, r.anchor[1] - BASE_LOT.y) >= BASE_LOT.clearM),
    'nothing inside base-lot clearance');
}
ok(clean.cars.every(c => (c.driveway_clear_m === null || c.driveway_clear_m >= 5) &&
  (c.building_clear_m === null || c.building_clear_m >= 3)),
  'cars clear driveways and doors');
let minSpacing = Infinity;
for (let i = 0; i < clean.cars.length; i++) {
  for (let j = i + 1; j < clean.cars.length; j++) {
    const a = clean.cars[i].anchor, b = clean.cars[j].anchor;
    minSpacing = Math.min(minSpacing, Math.hypot(a[0] - b[0], a[1] - b[1]));
  }
}
ok(minSpacing >= 34.5, `car spacing quiet (min ${minSpacing.toFixed(1)} m)`);

// Sanitizer rejects, never throws.
const dirty = sanitizePlacementData({
  frame: 'town.json scene metres',
  street_signs: [{ id: 's1', anchor: [0, 0], names: ['Only One'] },
    { id: 's2', anchor: [2196, -2446], names: ['A St', 'B St'] }],
  parked_cars: [
    { id: 'c1', anchor: [0, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 2, building_clear_m: 9 },
    { id: 'c2', anchor: [100, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: 1 },
    { id: 'c3', anchor: [200, 0], heading_deg: 90, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: null },
    { id: 'c3', anchor: [300, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: null },
    { id: 'c4', anchor: [NaN, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: null },
  ],
  driveway_aprons: [{ id: 'a1', anchor: [0, 100], heading_deg: 0, length_m: 99, width_m: 3.4 }],
});
ok(dirty.signs.length === 0 && dirty.cars.length === 1 && dirty.aprons.length === 0,
  'dirty records rejected (names/base-lot/driveway/door/dup/NaN/length)');
ok(sanitizePlacementData(null).rejected.length === 1, 'null doc rejected, no throw');
ok(sanitizePlacementData({ frame: 'data/world project metres', parked_cars: [] }).rejected[0].reason === 'wrong-frame',
  'wrong frame rejected wholesale');

// Collider == visible body footprint.
const pts = carColliderPts({ anchor: [10, 20], heading_deg: 0, length_m: 4.5, width_m: 1.8 });
ok(Math.abs(Math.max(...pts.map(p => p[0])) - 12.25) < 1e-9 &&
   Math.abs(Math.max(...pts.map(p => p[1])) - 20.9) < 1e-9,
  'collider corners match body footprint');

// Consumer: instancing, ground reseat, colliders = visible.
const scene = new THREE.Scene();
const authority = createGroundAuthority({ dem: () => 10 });
const sink = [];
const consumer = createPlacementConsumer({ scene, groundAuthority: authority, data: doc, colliderSink: sink });
const dbg = consumer.debug();
ok(dbg.meshes <= 7, `cheap draw calls (${dbg.meshes} meshes)`);
ok(sink.length === clean.cars.length && dbg.collidersInSink === clean.cars.length,
  'car colliders in sink while visible');
const bodyMesh = consumer.group.children.find(m => m.isInstancedMesh && m.count === clean.cars.length);
const before = new THREE.Matrix4();
bodyMesh.getMatrixAt(0, before);
const yBefore = before.elements[13];
authority.setGrid(() => 12.5);
bodyMesh.getMatrixAt(0, before);
ok(Math.abs(before.elements[13] - yBefore - 2.5) < 1e-6,
  'ground upgrade reseats car bodies (+2.5 m)');
authority.setMesh(() => 12.25);
bodyMesh.getMatrixAt(0, before);
ok(Math.abs(before.elements[13] - (12.25 + 0.42)) < 1e-6,
  'mesh authority is final seat');
consumer.setVisible(false);
ok(sink.length === 0 && consumer.group.visible === false,
  'hiding removes colliders (colliders = visible)');
consumer.setVisible(true);
ok(sink.length === clean.cars.length, 'showing restores colliders');
consumer.dispose();
ok(sink.length === 0 && !scene.children.includes(consumer.group),
  'dispose removes group and colliders');
ok(authority.dependentCount === 0, 'dispose unregisters reseat');

console.log(fails ? `${fails} FAILURES` : 'ALL PASS');
process.exit(fails ? 1 : 0);
