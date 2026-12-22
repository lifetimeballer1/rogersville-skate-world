// Functional doors: connected base-door asset, hinged open/close leaf,
// collision following state, and the walk-up prompt choice. Run by
// tests/test_doors_functional.py (pytest).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  DOOR_CONTRACTS, DOOR_OPEN_RAD, DOOR_REACH_M, isDoorFrameNode, isDoorLeafNode,
  nearestDoorPrompt, poseDoorTemplate, splitMergedLeaf, stepDoorAngle,
} from '../../web/doors.js';
import { MODEL_IDS } from '../../web/model_pack.js';
import {
  BASE_PIECE_NODE_NAMES, checkBasePieceContract,
} from '../../web/base_piece_models.js';
import { createHouseKit } from '../../web/base_house.js';
import { createBaseSystem } from '../../web/base.js';
import {
  EXPECTED_GLB_NODE_NAMES, createBaseHouseSite,
} from '../../web/base_house_site.js';

const ROOT = new URL('../../', import.meta.url);

// ---- 1. Walk-up prompt choice ----------------------------------------------
const candidates = [
  { kind: 'piece', key: 'door|1,2|0', x: 10, y: 10, open: false, blocked: false, label: 'door' },
  { kind: 'house', key: 'front_door', x: 2195, y: -2446, open: true, blocked: false, label: 'front door' },
];
let prompt = nearestDoorPrompt({ x: 10.8, y: 9.2 }, candidates);
assert.equal(prompt.kind, 'door');
assert.equal(prompt.label, 'Open door');
assert.equal(prompt.doorKey, 'door|1,2|0');
prompt = nearestDoorPrompt({ x: 2196.4, y: -2446 }, candidates);
assert.equal(prompt.label, 'Close front door');
assert.equal(prompt.doorKind, 'house');
assert.equal(nearestDoorPrompt({ x: 0, y: 0 }, candidates), null, 'out of reach: no prompt');
assert.equal(
  nearestDoorPrompt({ x: 10, y: 10 }, [{ ...candidates[0], blocked: true }]),
  null, 'barricaded door offers no toggle',
);
assert.ok(DOOR_REACH_M >= 2 && DOOR_REACH_M <= 3, 'reach reaches both faces of a 2 m edge');
console.log('PASS prompt: nearest unblocked door within reach, Open/Close labels, blocked/far silent');

// ---- 2. Connected asset: slot, contract and real GLB nodes agree -----------
assert.equal(MODEL_IDS.base.door, 'base-door', 'MODEL_IDS.base.door slot');
const manifest = JSON.parse(fs.readFileSync(new URL('models/manifest.json', ROOT), 'utf8'));
const doorEntry = manifest.models.find((m) => m.id === 'base-door');
assert.ok(doorEntry, 'base-door listed in models/manifest.json');
assert.deepEqual(
  (doorEntry.variants || []).map((v) => v.tier).sort(), [2, 3],
  'base-door tier variants listed',
);
function glbNodeNames(rel) {
  const buf = fs.readFileSync(new URL(rel, ROOT));
  const len = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.subarray(20, 20 + len).toString('utf8'));
  return gltf.nodes.map((n) => n.name);
}
for (const rel of [
  'models/base-door/base-door.glb',
  'models/base-door/base-door-t2.glb',
  'models/base-door/base-door-t3.glb',
]) {
  const names = new Set(glbNodeNames(rel));
  for (const need of BASE_PIECE_NODE_NAMES['base-door']) {
    assert.ok(names.has(need), `${rel} carries contract node ${need}`);
  }
  const scene = new THREE.Group();
  for (const name of names) { const o = new THREE.Object3D(); o.name = name; scene.add(o); }
  assert.equal(checkBasePieceContract('base-door', scene).ok, true, `${rel} passes contract`);
  // Every part node is classified frame or leaf, so nothing stays floating
  // across the opening when the door opens.
  for (const name of names) {
    if (name === 'BaseDoor_Root') continue;
    assert.ok(isDoorFrameNode(name) !== isDoorLeafNode(name), `${name} is exactly frame or leaf`);
  }
}
console.log('PASS asset: base-door slot + manifest tiers + contract nodes on the real GLBs, all parts classified');

// ---- 3. Posed GLB template: hinge, fit, merge, template untouched ----------
function mockDoorTemplate() {
  const scene = new THREE.Group();
  scene.name = 'Scene';
  const root = new THREE.Group();
  root.name = 'BaseDoor_Root';
  scene.add(root);
  const wood = new THREE.MeshBasicMaterial({ color: 0x8a5a33 });
  const iron = new THREE.MeshBasicMaterial({ color: 0x333333 });
  const part = (name, mat, sx, sy, sz, x, y, z) => {
    const geo = new THREE.BoxGeometry(sx, sy, sz);
    geo.translate(x, y, z); // baked geometry, node at origin, like the GLB
    const mesh = new THREE.Mesh(geo, mat);
    mesh.name = name;
    root.add(mesh);
    return mesh;
  };
  part('BaseDoor_Jamb_L', wood, 0.1, 2.04, 0.18, 0.55, 1.02, 0);
  part('BaseDoor_Jamb_R', wood, 0.1, 2.04, 0.18, -0.55, 1.02, 0);
  part('BaseDoor_Header', wood, 1.2, 0.16, 0.18, 0, 2.12, 0);
  part('BaseDoor_Plank_01', wood, 0.18, 1.98, 0.06, 0.4, 1.0, 0);
  part('BaseDoor_Plank_02', wood, 0.18, 1.98, 0.06, 0.2, 1.0, 0);
  part('BaseDoor_Plank_03', wood, 0.18, 1.98, 0.06, 0, 1.0, 0);
  part('BaseDoor_Plank_04', wood, 0.18, 1.98, 0.06, -0.2, 1.0, 0);
  part('BaseDoor_Plank_05', wood, 0.18, 1.98, 0.06, -0.4, 1.0, 0);
  part('BaseDoor_Latch_Knob', iron, 0.08, 0.08, 0.05, -0.35, 1.1, -0.08);
  part('BaseDoor_Hinge_Strap_Top', iron, 0.6, 0.06, 0.02, 0.25, 1.65, -0.08);
  return scene;
}
const tpl = mockDoorTemplate();
const closed = poseDoorTemplate(THREE, tpl, false);
const open = poseDoorTemplate(THREE, tpl, true);
assert.equal(closed.name, 'base-door-closed');
assert.equal(open.name, 'base-door-open');
assert.ok(Math.abs(closed.scale.x - 2 / 1.2) < 1e-9, 'fitted to the 2 m edge');
const closedPivot = closed.getObjectByName('base-door-leaf-pivot');
const openPivot = open.getObjectByName('base-door-leaf-pivot');
assert.equal(closedPivot.rotation.y, 0, 'closed leaf across the opening');
assert.equal(openPivot.rotation.y, DOOR_OPEN_RAD, 'open leaf hinged clear');
function meshCount(root) { let n = 0; root.traverse((o) => { if (o.isMesh) n++; }); return n; }
assert.ok(meshCount(closed) <= 4, `part meshes merged by material (got ${meshCount(closed)})`);
// Open leaf no longer spans the doorway centre; closed leaf does.
closed.updateMatrixWorld(true);
open.updateMatrixWorld(true);
const closedBox = new THREE.Box3().setFromObject(closedPivot);
const openBox = new THREE.Box3().setFromObject(openPivot);
assert.ok(closedBox.min.x < -0.6 && closedBox.max.x > 0.6, 'closed leaf fills the edge');
assert.ok(openBox.max.z > 0.8, 'open leaf swung to the inside face');
assert.ok(openBox.min.x > -0.2, 'open leaf clear of the doorway centre, gap passable');
// Template itself was not reparented or rotated.
assert.equal(tpl.getObjectByName('base-door-leaf-pivot'), undefined, 'template untouched');
assert.ok(tpl.getObjectByName('BaseDoor_Plank_01'), 'template leaf nodes stay put');
console.log('PASS posed asset: fitted to footprint, hinged open/closed, merged draws, template unmutated');

// ---- 4. Placeholder door also hinges (GLB-absent fallback) ------------------
const kit = createHouseKit(THREE);
const phClosed = kit.modelFor('door', { type: 'door' }, () => false);
const phOpen = kit.modelFor('door', { type: 'door' }, () => true);
assert.equal(phClosed.getObjectByName('house-door-leaf-pivot').rotation.y, 0);
assert.ok(phOpen.getObjectByName('house-door-leaf-pivot').rotation.y > 1.5, 'placeholder leaf swings open');
assert.ok(phOpen.getObjectByName('house-door-leaf'), 'open placeholder keeps its leaf');
console.log('PASS placeholder: hinged leaf open and closed, never frame-only');

// ---- 5. Placed door: visual state + collision follow open/closed -----------
const piecesData = JSON.parse(fs.readFileSync(new URL('data/game/base_pieces.json', ROOT), 'utf8'));
const sitesData = {
  sites: [{
    id: 'test-lot', name: 'Test lot', centre_m: [8, 8], origin_m: [0, 0], size_m: [16, 16],
    polygon_m: [[0, 0], [16, 0], [16, 16], [0, 16]],
  }],
};
let doorOpen = false;
const posedTpl = poseDoorTemplate(THREE, mockDoorTemplate(), false);
const posedOpenTpl = poseDoorTemplate(THREE, mockDoorTemplate(), true);
const base = createBaseSystem({
  THREE, scene: new THREE.Scene(), sampleGround: () => 0,
  sitesData, piecesData, siteId: 'test-lot',
  builders: kit.builders, overlapAllowed: kit.overlapAllowed,
  validateExtra: kit.validateExtra, outsidePad: 0.22,
  pieceModel: (type) => (type === 'door' ? (doorOpen ? posedOpenTpl : posedTpl) : kit.modelFor(type, { type }, () => doorOpen)),
});
assert.equal(await base.ready, true, 'base ready');
base.enter();
const floorPlace = base.tryPlace('floor', [3, 3], 0);
assert.equal(floorPlace.ok, true, 'floor places: ' + floorPlace.message);
const doorPlace = base.tryPlace('door', [3, 3.5], 0);
assert.equal(doorPlace.ok, true, 'door places on floor edge: ' + doorPlace.message);
const isOpen = (p) => p.type === 'door' && doorOpen;
let cols = base.getCollisionRects({ isOpen });
assert.ok(cols.some((c) => c.type === 'door' && c.solid), 'closed door collides');
doorOpen = true;
base.refreshModels();
cols = base.getCollisionRects({ isOpen });
assert.ok(!cols.some((c) => c.type === 'door'), 'open door passes');
doorOpen = false;
base.refreshModels();
cols = base.getCollisionRects({ isOpen });
assert.ok(cols.some((c) => c.type === 'door' && c.solid), 're-closed door collides again');
console.log('PASS placed door: collision present closed, absent open, back when re-closed');

// ---- 5b. Forgiving placement nudges respect house snap grids ---------------
{
  const nudgeBase = createBaseSystem({
    THREE, scene: new THREE.Scene(), sampleGround: () => 0,
    sitesData, piecesData, siteId: 'test-lot',
    builders: kit.builders, overlapAllowed: kit.overlapAllowed,
    validateExtra: kit.validateExtra, outsidePad: 0.22,
  });
  assert.equal(await nudgeBase.ready, true, 'nudge base ready');
  nudgeBase.enter();
  assert.equal(nudgeBase.tryPlace('floor', [3, 3], 0).ok, true, 'floor placed for nudge test');
  nudgeBase.setGhostType('floor');
  nudgeBase.setGhostRot(0);
  const floorNudge = nudgeBase.tryPlaceAt(7.5, 7.5); // quarter-cell [3.25, 3.25]
  assert.equal(floorNudge.ok, true, 'floor near-miss nudges onto an integer cell');
  assert.ok(Number.isInteger(floorNudge.cell[0]) && Number.isInteger(floorNudge.cell[1]), 'nudged floor is on the 2 m grid');
  nudgeBase.setGhostType('wall');
  nudgeBase.setGhostRot(0);
  const wallNudge = nudgeBase.tryPlaceAt(8, 8); // quarter-cell [3.5, 3.5]
  assert.equal(wallNudge.ok, true, 'wall near-miss nudges onto a floor edge');
  assert.ok(Number.isInteger(wallNudge.cell[0] * 2) && Number.isInteger(wallNudge.cell[1] * 2), 'nudged wall is on a half-cell');
  console.log('PASS placement nudges: floors/roofs land on whole cells, walls/doors on half-cells');
}

// ---- 5c. Hearth index follows removals and clears when absent on load ------
{
  const hb = createBaseSystem({
    THREE, scene: new THREE.Scene(), sampleGround: () => 0,
    sitesData, piecesData, siteId: 'test-lot',
  });
  assert.equal(await hb.ready, true, 'hearth base ready');
  hb.enter();
  assert.equal(hb.tryPlace('campfire', [1, 1], 0).ok, true, 'campfire placed');
  assert.equal(hb.tryPlace('stash', [3, 1], 0).ok, true, 'stash placed');
  assert.equal(hb.claimHearth('test-lot', 1).ok, true, 'hearth claimed on stash');
  hb.selectAt(3, 3);
  assert.equal(hb.removeSelected().ok, true, 'campfire removed');
  assert.equal(hb.getHearth().pieceIndex, 0, 'hearth reindexed after an earlier piece is removed');
  const saved = hb.serialize();
  assert.equal(hb.load({ version: 2, siteId: 'test-lot', pieces: saved.pieces }).ok, true, 'load without hearth');
  assert.equal(hb.getHearth(), null, 'load clears a hearth absent from the save');
  assert.equal(hb.claimHearth('test-lot', 0).ok, true, 'hearth claimed on stash again');
  hb.selectAt(7, 3);
  assert.equal(hb.removeSelected().ok, true, 'stash removed');
  assert.equal(hb.getHearth(), null, 'removing the hearth piece clears the hearth');
  console.log('PASS hearth index: reindexed on earlier removal, cleared on own removal and absent load');
}

// ---- 6. House front door: merged GLB leaf extracted and swung --------------
function mergedBoxMesh(name, boxes) {
  // boxes: [sx, sy, sz, x, y, z]; concatenated non-indexed triangles.
  const positions = [];
  const normals = [];
  for (const [sx, sy, sz, x, y, z] of boxes) {
    const geo = new THREE.BoxGeometry(sx, sy, sz).toNonIndexed();
    geo.translate(x, y, z);
    positions.push(...geo.attributes.position.array);
    normals.push(...geo.attributes.normal.array);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial());
  mesh.name = name;
  return mesh;
}
function mockHouseTemplate() {
  const root = new THREE.Group();
  root.name = 'base-house';
  for (const name of EXPECTED_GLB_NODE_NAMES) {
    if (name === 'base-house') continue;
    const o = new THREE.Object3D();
    o.name = name;
    if (name === 'front_door') o.position.set(3.03, 1.18, 0);
    root.add(o);
  }
  // Wall mass + door leaf baked into one Paint mesh, like the real GLB.
  root.add(mergedBoxMesh('BaseHouse_Paint', [
    [0.2, 2.7, 8, 3.0, 1.35, 0], // east wall slab (centroids outside leaf box in z for most tris)
    [0.08, 1.9, 1.1, 3.05, 1.15, 0], // door leaf
  ]));
  root.add(mergedBoxMesh('BaseHouse_ink', [
    [0.1, 1.95, 1.16, 3.08, 1.15, 0], // ink hull around the leaf
  ]));
  const scene = new THREE.Group();
  scene.add(root);
  return scene;
}
const house = createBaseHouseSite({
  THREE, scene: new THREE.Scene(),
  state: { doorOpen: false, openings: {} },
});
assert.equal(house.doorVisualState().source, 'stand-in');
assert.ok(house.getColliders().some((c) => c.id === 'front_door'), 'stand-in closed door collides');
assert.equal(house.useModelTemplate(mockHouseTemplate()), true, 'merged house GLB accepted');
let vis = house.doorVisualState();
assert.equal(vis.source, 'new:base-house');
assert.ok(vis.modelLeafExtractedTris > 0, `leaf triangles extracted from merged mesh (${vis.modelLeafExtractedTris})`);
assert.equal(vis.modelRotation, 0, 'model leaf closed across the gap');
assert.ok(house.getColliders().some((c) => c.id === 'front_door'), 'model closed door collides');
assert.equal(house.setDoorOpen(true).ok, true);
vis = house.doorVisualState();
assert.equal(vis.targetRotation, -1.15, 'open target set');
assert.ok(vis.modelRotation > -1.15, 'leaf animates, does not teleport');
for (let i = 0; i < 60; i++) house.tickDoor(1 / 60);
vis = house.doorVisualState();
assert.ok(vis.modelRotation < -1, 'model leaf swings open with state');
assert.ok(!house.getColliders().some((c) => c.id === 'front_door'), 'open front door passes');
assert.equal(house.setDoorOpen(false).ok, true);
for (let i = 0; i < 60; i++) house.tickDoor(1 / 60);
assert.equal(house.doorVisualState().modelRotation, 0, 'model leaf closes again');
assert.ok(house.getColliders().some((c) => c.id === 'front_door'), 're-closed front door collides');
// Barricade blocks the toggle and keeps the collider.
house.barricade('front_door');
assert.equal(house.setDoorOpen(true).ok, false, 'barricaded door cannot open');
assert.ok(house.getColliders().some((c) => c.id === 'front_door'), 'barricaded door collides');
console.log('PASS house door: merged leaf extracted, swings with state, collider follows, barricade blocks');

// Normalized COLOR_0 (the house Paint mesh) survives the split as 0..1
// floats, not raw 0..255 bytes.
{
  const paint = mergedBoxMesh('BaseHouse_Paint', [[0.08, 1.9, 1.1, 3.05, 1.15, 0]]);
  const count = paint.geometry.attributes.position.count;
  const colors = new THREE.BufferAttribute(new Uint8Array(count * 3).fill(128), 3, true);
  paint.geometry.setAttribute('color', colors);
  const split = splitMergedLeaf(THREE, [paint],
    { x0: 2.94, x1: 3.24, y0: 0.31, y1: 2.13, z0: -0.615, z1: 0.615 }, [3.03, 0, 0.58]);
  assert.ok(split && split.extracted > 0, 'colored leaf extracted');
  const leafColor = split.pivot.children[0].geometry.attributes.color;
  assert.ok(leafColor, 'leaf keeps color attribute');
  assert.ok(Math.abs(leafColor.array[0] - 128 / 255) < 0.01,
    `color denormalized (got ${leafColor.array[0]})`);
}

// splitMergedLeaf leaves a mesh with no matching triangles untouched.
const untouched = mergedBoxMesh('BaseHouse_Paint', [[1, 1, 1, 0, 0.5, 0]]);
const before = untouched.geometry;
assert.equal(
  splitMergedLeaf(THREE, [untouched], { x0: 9, x1: 10, y0: 0, y1: 2, z0: -1, z1: 1 }, [9.5, 0, 0]),
  null, 'no match: null',
);
assert.equal(untouched.geometry, before, 'no match: geometry untouched');
// ---- 7. Door contract + swing step -----------------------------------------
for (const id of ['base-door', 'base-house']) {
  const c = DOOR_CONTRACTS[id];
  assert.ok(c && c.enterable, `${id} contract: enterable`);
  for (const field of ['hingeSide', 'swing', 'prompt', 'collision', 'persists', 'boardedVariant']) {
    assert.ok(typeof c[field] === 'string' && c[field].length > 3, `${id} contract ${field}`);
  }
  assert.ok(c.openAngleRad > 0.5 && c.leafWidthM > 0.5 && c.leafHeightM > 1.5, `${id} contract dims`);
}
assert.equal(stepDoorAngle(0, 1.85, 0), 0, 'no dt, no swing');
assert.ok(stepDoorAngle(0, 1.85, 1 / 60) > 0, 'swing advances');
let angle = 0;
for (let i = 0; i < 120; i++) angle = stepDoorAngle(angle, 1.85, 1 / 60);
assert.equal(angle, 1.85, 'swing lands exactly on target, no overshoot');
console.log('PASS contract: enterable assets carry hinge/leaf/swing/prompt/collision/persistence; swing steps clean');
console.log('PASS doors functional test');
