// Route-stop marker visibility guards (2026-12-19): the 11 pinned travel
// beats must read at skating/driving distance (tall post + reflector plate
// + worn patch + scaled beacon) without breaking the phone budget: no new
// models/textures/lights, at most 3 extra instanced draw calls and 700
// triangles total, and the marker footprint must stay off the asphalt.
// Stops placed/off-asphalt/unlocked across seeds stays guarded by
// road_travel_beats_test.mjs; this file re-checks clearance with the
// marker footprint included. Run: node tests/js/route_stop_markers_test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../web/three.module.js';
import { register } from 'node:module';

const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const { createScavenge, ROUTE_STOP_MARKER } = await import('../../web/scavenge.js');
const { ROUTE_STOPS } = await import('../../web/loot_director.js');
const { roadClearance } = await import('../../web/loot_places.js');

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

const town = JSON.parse(fs.readFileSync(
  new URL('../../town.json', import.meta.url), 'utf8'));

// 1. Marker footprint stays off asphalt at every pinned stop: patch edge
//    and post both keep >0.5 m of clearance beyond the road ribbon.
for (const stop of ROUTE_STOPS) {
  const clearance = roadClearance(stop.x, stop.y, town.roads);
  ok(clearance - ROUTE_STOP_MARKER.patchRadiusM * 1.12 > 0.5,
    `${stop.id}: patch edge clearance ${(clearance - ROUTE_STOP_MARKER.patchRadiusM * 1.12).toFixed(2)} m`);
  ok(clearance - ROUTE_STOP_MARKER.postOffsetM > 0.5,
    `${stop.id}: post clearance ${(clearance - ROUTE_STOP_MARKER.postOffsetM).toFixed(2)} m`);
}
console.log('PASS marker footprint off asphalt at all 11 stops');

// 2. Build the real place list shape: 11 route stops + ordinary places.
const places = [
  ...ROUTE_STOPS.map((s) => ({ ...s, access: 'ground', locked: null })),
  { id: 'place:home', x: 154, y: -683, kind: 'house', visualKind: 'fridge', label: 'House cache' },
  { id: 'place:strip', x: 2180, y: -2650, kind: 'store', visualKind: 'toolbox', label: 'Store cache' },
];
const scene = new THREE.Scene();
const loot = createScavenge({ scene, groundHeight: () => 0, places });

const byName = new Map();
let lights = 0;
scene.traverse((o) => {
  if (o.isLight) lights += 1;
  if (o.name) byName.set(o.name, o);
});
const posts = byName.get('route-stop-posts');
const plates = byName.get('route-stop-plates');
const patches = byName.get('route-stop-patches');
ok(posts && posts.isInstancedMesh && posts.count === ROUTE_STOPS.length,
  'one instanced post mesh, one post per stop');
ok(plates && plates.isInstancedMesh && plates.count === ROUTE_STOPS.length * 2,
  'one instanced plate mesh, crossed pair per stop');
ok(patches && patches.isInstancedMesh && patches.count === ROUTE_STOPS.length,
  'one instanced patch mesh, one patch per stop');
ok(lights === 0, 'markers add no dynamic lights');
for (const mesh of [posts, plates, patches]) {
  ok(!mesh.material.map, `${mesh.name}: no texture (no new preload)`);
}

// 3. Budget census: <=3 draw calls, <=700 triangles for all 11 stops.
const census = loot.routeMarkers();
ok(census.stops === ROUTE_STOPS.length, `census stops ${census.stops}`);
ok(census.drawCalls <= ROUTE_STOP_MARKER.drawCalls,
  `census draw calls ${census.drawCalls} <= ${ROUTE_STOP_MARKER.drawCalls}`);
ok(census.triangles <= ROUTE_STOP_MARKER.maxTriangles,
  `census triangles ${census.triangles} <= ${ROUTE_STOP_MARKER.maxTriangles}`);
console.log(`PASS marker census: ${census.drawCalls} draw calls, ${census.triangles} triangles, ${census.stops} stops`);

// 4. Readability geometry: post is tall, plate sits near eye-plus height,
//    patch is a real cleared disc, post stands beside (not through) prop.
posts.geometry.computeBoundingBox();
const postH = posts.geometry.boundingBox.max.y - posts.geometry.boundingBox.min.y;
ok(postH >= 2.2, `post height ${postH.toFixed(2)} m >= 2.2 m`);
patches.geometry.computeBoundingBox();
const patchR = patches.geometry.boundingBox.max.x;
ok(patchR >= 1.2, `patch radius ${patchR.toFixed(2)} m >= 1.2 m`);
{
  const m = new THREE.Matrix4();
  const pos = new THREE.Vector3();
  const quat = new THREE.Quaternion();
  const scale = new THREE.Vector3();
  plates.getMatrixAt(0, m);
  m.decompose(pos, quat, scale);
  ok(pos.y >= 1.9, `plate centre height ${pos.y.toFixed(2)} m >= 1.9 m`);
  posts.getMatrixAt(0, m);
  m.decompose(pos, quat, scale);
  const stop = ROUTE_STOPS[0];
  const offset = Math.hypot(pos.x - stop.x, -pos.z - stop.y);
  ok(offset > 0.6 && offset < 1.2, `post offset ${offset.toFixed(2)} m beside prop`);
}

// 5. Route beacon instance is scaled up vs an ordinary place's, in the
//    same two instanced meshes (zero extra beacon draws).
{
  const beams = byName.get('scavenge-beacon-beams');
  const dias = byName.get('scavenge-beacon-diamonds');
  ok(beams.count === places.length && dias.count === places.length,
    'beacon instance count unchanged (one per place)');
  const m = new THREE.Matrix4();
  const pos = new THREE.Vector3();
  const quat = new THREE.Quaternion();
  const scale = new THREE.Vector3();
  beams.getMatrixAt(0, m); m.decompose(pos, quat, scale);
  ok(scale.x >= 1.8 && scale.y > 1, `route beam scale ${scale.x.toFixed(2)}x${scale.y.toFixed(2)}`);
  const ordinary = places.length - 1;
  beams.getMatrixAt(ordinary, m); m.decompose(pos, quat, scale);
  ok(Math.abs(scale.x - 1) < 1e-6, 'ordinary beam scale stays 1');
  dias.getMatrixAt(0, m); m.decompose(pos, quat, scale);
  ok(scale.x >= 1.4, `route diamond scale ${scale.x.toFixed(2)}`);
}

// 6. Searched stop: plate dims (beacon already hides), post/patch remain.
{
  const scene2 = new THREE.Scene();
  const loot2 = createScavenge({
    scene: scene2, groundHeight: () => 0,
    places: [{ ...ROUTE_STOPS[0], empty: true }],
  });
  let plateMesh = null;
  scene2.traverse((o) => { if (o.name === 'route-stop-plates') plateMesh = o; });
  const c = new THREE.Color();
  plateMesh.getColorAt(0, c);
  const live = new THREE.Color();
  plates.getColorAt(0, live);
  ok(c.r + c.g + c.b < live.r + live.g + live.b,
    'searched stop plate dims below live plate');
  ok(loot2.routeMarkers().stops === 1, 'searched stop keeps its marker');
}

// 7. No route stops -> no marker meshes, no extra draw calls.
{
  const scene3 = new THREE.Scene();
  const loot3 = createScavenge({
    scene: scene3, groundHeight: () => 0,
    places: [{ id: 'place:x', x: 0, y: 0, kind: 'container', visualKind: 'crate' }],
  });
  let markerMeshes = 0;
  scene3.traverse((o) => { if (o.name && o.name.startsWith('route-stop-')) markerMeshes += 1; });
  ok(markerMeshes === 0, 'no route stops, no marker meshes');
  ok(loot3.routeMarkers().drawCalls === 0, 'no route stops, zero marker draws');
  ok(loot.drawCalls - loot3.drawCalls >= ROUTE_STOP_MARKER.drawCalls,
    'drawCalls getter accounts for marker meshes');
}

console.log(`route_stop_markers PASS (${checks} checks)`);
