// Headless tests for web/placement_consumer.js (Layout A driveways /
// signs / cars) against the real data/game/placement.json.
// Run: node tools/test_placement_consumer.mjs
import { readFileSync } from 'node:fs';
import * as THREE from '../web/three.module.js';
import {
  sanitizePlacementData, carColliderPts, createPlacementConsumer,
  BASE_LOT, HOME_1205, SPAWN_1295, CAR_MODEL_IDS, carModelFor,
  signAtlasLayout, drivewaySegments,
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
// Layout A clearances: signs/cars out of Lee lot + 1205 claim lot, cars
// out of 1295 spawn; driveways exempt at 1295/1205 (actual drives).
for (const rows of [clean.signs, clean.cars]) {
  ok(rows.every(r => Math.hypot(r.anchor[0] - BASE_LOT.x, r.anchor[1] - BASE_LOT.y) >= BASE_LOT.clearM &&
                     Math.hypot(r.anchor[0] - HOME_1205.x, r.anchor[1] - HOME_1205.y) >= HOME_1205.clearM),
    'signs/cars clear Lee lot and 1205 claim lot');
}
ok(clean.cars.every(c => Math.hypot(c.anchor[0] - SPAWN_1295.x, c.anchor[1] - SPAWN_1295.y) >= SPAWN_1295.clearM),
  'cars clear 1295 spawn');
ok(clean.aprons.some(a => Math.hypot(a.anchor[0] - SPAWN_1295.x, a.anchor[1] - SPAWN_1295.y) < 30),
  'actual 1295 shared drive still drawn (driveway exemption)');
ok(clean.cars.every(c => (c.driveway_clear_m === null || c.driveway_clear_m >= 5) &&
  (c.building_clear_m === null || c.building_clear_m >= 3)),
  'cars clear driveways and doors');
// New assets only: every car names a modeled GLB, and the JS mirror of
// the generator pick agrees with the shipped data for every record.
ok(clean.cars.every(c => CAR_MODEL_IDS.includes(c.model_id)),
  'every car model_id is a new modeled asset');
ok(clean.cars.every(c => carModelFor(c.id, c.road_name) === c.model_id),
  'JS carModelFor matches generator model_id for all cars');
const manifest = JSON.parse(readFileSync(new URL('../models/manifest.json', import.meta.url), 'utf8'));
const manifestIds = new Set(manifest.models.map(m => m.id));
ok([...new Set(clean.cars.map(c => c.model_id))].every(id => manifestIds.has(id)),
  'car model_ids present in models/manifest.json');
// Full driveways: road end -> building end, surface tagged, segmented.
ok(clean.aprons.every(a => Array.isArray(a.end) &&
    Math.abs(Math.hypot(a.end[0] - a.anchor[0], a.end[1] - a.anchor[1]) - a.length_m) < 0.05 &&
    (a.surface === 'concrete' || a.surface === 'gravel')),
  'driveways carry building end + surface, length = anchor->end');
ok(clean.aprons.every(a => a.length_m > 6), 'driveways are full strips, not 6 m apron stubs');
const segTotal = clean.aprons.reduce((n, a) => n + drivewaySegments(a).length, 0);
ok(segTotal > clean.aprons.length * 3, `driveway ground segments (${segTotal})`);
const oneSeg = drivewaySegments(clean.aprons[0]);
ok(oneSeg[0].widthA > oneSeg[0].widthB, 'road-end segment flares at the actual road');
// Named signs: atlas covers every unique road name exactly once.
const names = clean.signs.flatMap(s => s.names.slice(0, 2));
const atlas = signAtlasLayout(names);
ok(atlas.unique.length === new Set(names).size && atlas.cells.size === atlas.unique.length,
  `sign atlas one cell per unique name (${atlas.unique.length})`);
ok(names.includes('Turner Lindsey Road') && names.includes('Coleman Drive'),
  'Day-1 junction sign names present (Coleman / Turner Lindsey)');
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
    { id: 's2', anchor: [2196, -2446], names: ['A St', 'B St'] },
    { id: 's3', anchor: [150, -685], names: ['A St', 'B St'] }],
  parked_cars: [
    { id: 'c1', anchor: [0, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 2, building_clear_m: 9 },
    { id: 'c2', anchor: [100, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: 1 },
    { id: 'c3', anchor: [200, 0], heading_deg: 90, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: null },
    { id: 'c3', anchor: [300, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: null },
    { id: 'c4', anchor: [NaN, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: null },
    { id: 'c5', anchor: [26, -630], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: 9 },
    { id: 'c6', anchor: [400, 0], heading_deg: 0, length_m: 4.5, width_m: 1.8, driveway_clear_m: 9, building_clear_m: 9, model_id: 'kenney-old-car' },
  ],
  driveway_aprons: [
    { id: 'a1', anchor: [0, 100], heading_deg: 0, length_m: 999, width_m: 3.4 },
    { id: 'a2', anchor: [0, 200], end: [30, 200], heading_deg: 0, length_m: 30, width_m: 3.4, surface: 'asphalt' },
    { id: 'a3', anchor: [26, -630], end: [60, -640], heading_deg: 0, length_m: 35, width_m: 3.4, surface: 'concrete' },
  ],
});
ok(dirty.signs.length === 0 && dirty.cars.length === 1 && dirty.aprons.length === 1,
  'dirty rejected (names/lots/spawn/driveway/door/dup/NaN/old-model/length/surface); 1295 drive kept');
ok(dirty.cars[0].model_id && CAR_MODEL_IDS.includes(dirty.cars[0].model_id),
  'missing model_id assigned a new asset, not a stand-in');
ok(sanitizePlacementData(null).rejected.length === 1, 'null doc rejected, no throw');
ok(sanitizePlacementData({ frame: 'data/world project metres', parked_cars: [] }).rejected[0].reason === 'wrong-frame',
  'wrong frame rejected wholesale');

// Collider == visible footprint.
const pts = carColliderPts({ anchor: [10, 20], heading_deg: 0, length_m: 4.5, width_m: 1.8 });
ok(Math.abs(Math.max(...pts.map(p => p[0])) - 12.25) < 1e-9 &&
   Math.abs(Math.max(...pts.map(p => p[1])) - 20.9) < 1e-9,
  'collider corners match body footprint');

// Consumer with fake new-asset templates (GLB convention: length along
// Z, front -Z, ground pivot y=0, ~4.93 m sedan nominal).
function fakeCarTemplate() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.BoxGeometry(1.9, 1.0, 4.93),
    new THREE.MeshStandardMaterial({ color: 0x888888 }));
  body.position.y = 0.7;
  const cabin = new THREE.Mesh(
    new THREE.BoxGeometry(1.7, 0.6, 2.4),
    new THREE.MeshStandardMaterial({ color: 0x222222 }));
  cabin.position.y = 1.4;
  g.add(body, cabin);
  return g;
}
const templates = {};
for (const id of new Set(clean.cars.map(c => c.model_id))) templates[id] = fakeCarTemplate();

const scene = new THREE.Scene();
const authority = createGroundAuthority({ dem: () => 10 });
const sink = [];
const consumer = createPlacementConsumer({
  scene, groundAuthority: authority, data: doc, colliderSink: sink, templates,
});
const dbg = consumer.debug();
ok(dbg.counts.carsSpawned === clean.cars.length && dbg.counts.carsSkipped === 0,
  `all cars spawn as new GLBs (${dbg.counts.carsSpawned})`);
ok(dbg.counts.signNames === atlas.unique.length && dbg.counts.drivewaySegments === segTotal,
  'debug counts: sign names + driveway segments');
ok(dbg.meshes <= 30, `bounded draw calls (${dbg.meshes} meshes)`);
ok(sink.length === clean.cars.length && dbg.collidersInSink === clean.cars.length,
  'car colliders in sink while visible');
// Scaled footprint: 4.5 m record / 4.93 nominal -> collider length 4.5.
const c0 = consumer.colliders[0];
const c0len = Math.hypot(c0.pts[0][0] - c0.pts[3][0], c0.pts[0][1] - c0.pts[3][1]);
ok(Math.abs(c0len - 4.5) < 0.01, `collider = scaled visible length (${c0len.toFixed(2)} m)`);
// Ground reseat moves car instances.
const carMesh = consumer.group.children.find(m => m.isInstancedMesh && m.name.startsWith('placement-car-'));
const before = new THREE.Matrix4();
carMesh.getMatrixAt(0, before);
const yBefore = before.elements[13];
authority.setGrid(() => 12.5);
carMesh.getMatrixAt(0, before);
ok(Math.abs(before.elements[13] - yBefore - 2.5) < 1e-6,
  'ground upgrade reseats cars (+2.5 m)');
// Distance selection: far focus shows no cars, spawn focus shows the
// Turner Lindsey car; colliders stay (layer visible, update is 700 m).
ok(consumer.update(-10000, 10000) === 0, 'distance set empties far from town');
const nearSpawn = consumer.update(SPAWN_1295.x, SPAWN_1295.y);
ok(nearSpawn > 0 && nearSpawn < clean.cars.length,
  `distance set at 1295 spawn (${nearSpawn} cars within 700 m)`);
ok(sink.length === clean.cars.length, 'colliders unchanged by distance set');
consumer.setVisible(false);
ok(sink.length === 0 && consumer.group.visible === false,
  'hiding removes colliders (colliders = visible)');
consumer.setVisible(true);
ok(sink.length === clean.cars.length, 'showing restores colliders');
consumer.dispose();
ok(sink.length === 0 && !scene.children.includes(consumer.group),
  'dispose removes group and colliders');
ok(authority.dependentCount === 0, 'dispose unregisters reseat');

// Missing GLB: spawns nothing, no collider, no old box stand-in.
const bare = createPlacementConsumer({ scene: new THREE.Scene(), data: doc, colliderSink: [] });
const bareDbg = bare.debug();
ok(bareDbg.counts.carsSpawned === 0 && bareDbg.counts.carsSkipped === clean.cars.length &&
   bareDbg.colliders === 0,
  'missing car GLBs spawn nothing (no stand-ins, no invisible colliders)');
ok(bareDbg.counts.signs === clean.signs.length && bareDbg.counts.aprons === clean.aprons.length,
  'signs/driveways still draw without car models');
bare.dispose();

console.log(fails ? `${fails} FAILURES` : 'ALL PASS');
process.exit(fails ? 1 : 0);
