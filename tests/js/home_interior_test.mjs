// Starter-home interior and porch fixtures: 0.5 m grid, marked spots, wall,
// aisle, steps, clear 0.8 m paths, save and collision rules. Run by pytest.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  createBaseHouseSite, HOME_1205_HOUSE_SPEC, HOME_INTERIOR_TYPES, HOME_PORCH_TYPES,
  homeInteriorBounds, homeInteriorAisle, homePorchBounds, homeFixtureSpots,
  homePorchFixtureBounds, validateHomeInterior, validateHomePorch,
} from '../../web/base_house_site.js';
import { createBaseSystem } from '../../web/base.js';

const house = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), spec: HOME_1205_HOUSE_SPEC,
});
const spec = HOME_1205_HOUSE_SPEC;
const inner = homeInteriorBounds(spec);
const aisle = homeInteriorAisle(spec);
const porch = homePorchBounds(spec);
const origin = spec.origin_m;
const DIMS = {
  workbench: [2, 1], bedroll: [2, 1], stash: [1, 1],
  water_collector: [1, 1], campfire: [1, 1], board_rack: [1, 1],
};
const SITE = { id: spec.siteId };

function centre(cell) {
  return {
    x: origin[0] + (cell[0] + 0.5) * 2,
    y: origin[1] + (cell[1] + 0.5) * 2,
  };
}
function cellFor(x, y) {
  return [Math.round(((x - origin[0]) / 2 - 0.5) * 4) / 4,
    Math.round(((y - origin[1]) / 2 - 0.5) * 4) / 4];
}
function footprint(type, cell, rot) {
  const c = centre(cell);
  let [w, d] = DIMS[type] || [1, 1];
  if (rot) [w, d] = [d, w];
  return { cx: c.x, cy: c.y, w, d, hw: w / 2, hd: d / 2 };
}
function ctx(pieces = []) {
  return {
    site: SITE,
    pieces: pieces.map((p) => ({ type: p.type, cell: p.cell, rot: p.rot ? 1 : 0 })),
    footprint,
  };
}
function check(type, x, y, rot, pieces = []) {
  const cell = cellFor(x, y);
  return house.validatePlacement(type, cell, rot ? 1 : 0, ctx(pieces));
}

const spots = homeFixtureSpots(spec);
const spot = (id) => spots.find((s) => s.id === id);

assert.deepEqual([...HOME_INTERIOR_TYPES],
  ['workbench', 'bedroll', 'stash', 'water_collector', 'campfire', 'board_rack']);
assert.deepEqual([...HOME_PORCH_TYPES],
  ['stash', 'water_collector', 'campfire', 'board_rack']);
assert.equal(spots.length, 8, 'four interior + four porch marked spots');
for (const id of ['inside-stash', 'inside-water', 'inside-campfire', 'inside-board-rack',
  'porch-campfire', 'porch-board-rack', 'porch-stash', 'porch-water']) {
  assert.ok(spot(id), 'marked spot ' + id);
}
for (const type of HOME_PORCH_TYPES) {
  assert.ok(spots.some((s) => s.type === type && s.zone === 'interior'), type + ' has an interior spot');
  assert.ok(spots.some((s) => s.type === type && s.zone === 'porch'), type + ' has a porch spot');
}
assert.ok(inner.x0 > spec.body.x0 && inner.x1 < spec.body.x1, 'wall inner faces inset');
assert.ok(aisle.x1 <= inner.x1 + 1e-9 && aisle.y1 - aisle.y0 >= 1.2 - 1e-9, '1.2 m front aisle');
assert.ok(porch.x0 >= spec.body.x1 - 1e-9 && porch.x1 - porch.x0 >= 3 - 1e-9, '3 m front porch apron');
const porchInner = homePorchFixtureBounds(spec);
assert.ok(porchInner.x0 > porch.x0 && porchInner.x1 < porch.x1, 'porch fixtures stay off the apron edge');
for (const s of spots) {
  const b = s.zone === 'interior' ? inner : porchInner;
  assert.ok(s.x - 0.5 >= b.x0 - 1e-9 && s.x + 0.5 <= b.x1 + 1e-9
    && s.y - 0.5 >= b.y0 - 1e-9 && s.y + 0.5 <= b.y1 + 1e-9,
  s.id + ' fits inside its zone');
  const cell = cellFor(s.x, s.y);
  const c = centre(cell);
  assert.ok(Math.abs(c.x - s.x) < 1e-6 && Math.abs(c.y - s.y) < 1e-6,
    s.id + ' sits on the 0.5 m placement grid');
}
const steps = spec.steps;
for (const s of spots.filter((x) => x.zone === 'porch')) {
  const r = { x0: s.x - 0.5, x1: s.x + 0.5, y0: s.y - 0.5, y1: s.y + 0.5 };
  assert.ok(!(r.x0 < steps.x1 + 0.1 && r.x1 > steps.x0 - 0.1
    && r.y0 < steps.y1 + 0.1 && r.y1 > steps.y0 - 0.1),
  s.id + ' keeps the front steps clear');
}

// ---- first home slice: workbench, bedroll and stash stay valid ------------
const workbench = { type: 'workbench', cell: cellFor(148, -683), rot: 1 };
const bed = { type: 'bedroll', cell: cellFor(150, -680), rot: 0 };
const insideStashSpot = spot('inside-stash');
const stash = { type: 'stash', cell: cellFor(insideStashSpot.x, insideStashSpot.y), rot: 0 };
assert.equal(check('workbench', 148, -683, 1), null, 'workbench fits inside the west wall');
assert.equal(check('bedroll', 150, -680, 0), null, 'bed fits inside the north wall');
assert.equal(check('stash', insideStashSpot.x, insideStashSpot.y, 0), null,
  'stash fits its marked interior spot');
assert.equal(check('bedroll', 150, -680, 0, [workbench]), null, 'bed keeps a clear path past the workbench');
assert.equal(check('stash', insideStashSpot.x, insideStashSpot.y, 0, [workbench, bed]), null,
  'all three fixtures keep a clear 0.8 m path from the door');

const wall = check('bedroll', 152.8, -683, 0);
assert.equal(wall && wall.reason, 'interior-wall', 'fixture overlapping the east wall is rejected');
const blockedAisle = check('stash', 152, -683, 0);
assert.equal(blockedAisle && blockedAisle.reason, 'interior-aisle', 'front-door aisle stays clear');
const wrongType = check('fence', 150, -683, 0);
assert.equal(wrongType && wrongType.reason, 'house', 'only home fixtures go inside the room');
assert.match(wrongType.message, /water collector/, 'interior refusal lists the fixture pool');
assert.equal(house.validatePlacement('workbench', cellFor(150, -683), 0, {
  ...ctx([]), site: { id: 'lee-st-house' },
}), null, 'other base sites ignore the starter-house interior');

// ---- new interior fixtures snap/validate at their marked spots ------------
const interiorSpots = spots.filter((s) => s.zone === 'interior');
const allInterior = [workbench, bed, ...interiorSpots.map((s) => ({
  type: s.type, cell: cellFor(s.x, s.y), rot: 0,
}))];
for (const s of interiorSpots) {
  const others = allInterior.filter((p) => !(p.type === s.type && p.cell[0] === cellFor(s.x, s.y)[0]
    && p.cell[1] === cellFor(s.x, s.y)[1]));
  assert.equal(check(s.type, s.x, s.y, 0, others), null,
    s.id + ' fits with every interior fixture placed');
}
const giantInner = (type, cell, rot) => (type === 'stash'
  ? { cx: 150, cy: -683, w: 5.8, d: 7.8, hw: 2.9, hd: 3.9 }
  : footprint(type, cell, rot));
const innerBlocked = validateHomeInterior('campfire',
  footprint('campfire', cellFor(spot('inside-campfire').x, spot('inside-campfire').y), 0),
  [{ type: 'stash', cell: [0, 0], rot: 0 }], giantInner, spec);
assert.equal(innerBlocked && innerBlocked.reason, 'interior-path', 'blocked interior path is rejected');

// ---- porch fixture pool: spots, steps, bound edge and clear path ----------
const porchSpots = spots.filter((s) => s.zone === 'porch');
for (const s of porchSpots) {
  assert.equal(check(s.type, s.x, s.y, 0), null, s.id + ' validates on the porch');
}
const allPorch = porchSpots.map((s) => ({ type: s.type, cell: cellFor(s.x, s.y), rot: 0 }));
for (const s of porchSpots) {
  const others = allPorch.filter((p) => !(p.type === s.type && p.cell[0] === cellFor(s.x, s.y)[0]
    && p.cell[1] === cellFor(s.x, s.y)[1]));
  assert.equal(check(s.type, s.x, s.y, 0, others), null,
    s.id + ' keeps a clear porch path with every porch fixture placed');
}
const workbenchPorch = check('workbench', 155, -680, 0);
assert.equal(workbenchPorch && workbenchPorch.reason, 'porch',
  'porch pool is stash, water collector, campfire and board rack');
const offPorch = check('stash', 156, -680, 0);
assert.equal(offPorch && offPorch.reason, 'porch-bounds', 'fixture hanging off the apron edge is rejected');
const onSteps = check('campfire', 154.5, -683, 0);
assert.equal(onSteps && onSteps.reason, 'porch-steps', 'front steps stay clear of porch fixtures');
const giantPorch = (type, cell, rot) => (type === 'stash'
  ? { cx: 154.5, cy: -683, w: 2.2, d: 8, hw: 1.1, hd: 4 }
  : footprint(type, cell, rot));
const porchBlocked = validateHomePorch('campfire',
  footprint('campfire', cellFor(spot('porch-campfire').x, spot('porch-campfire').y), 0),
  [{ type: 'stash', cell: [0, 0], rot: 0 }], giantPorch, spec);
assert.equal(porchBlocked && porchBlocked.reason, 'porch-path', 'blocked porch path is rejected');

// ---- snapping: grid for workbench/bedroll, spots for new fixtures ----------
const snapInside = house.snapAnchor('workbench', 147.3, -683.2);
assert.deepEqual(snapInside, { x: 147.5, y: -683, anchor: 'Inside the home' });
const snapCarport = house.snapAnchor('workbench', 150, -689);
assert.ok(snapCarport && snapCarport.anchor === 'Workbench under the carport', 'carport anchor still works');
assert.deepEqual(house.snapAnchor('stash', 151.2, -680.2),
  { x: insideStashSpot.x, y: insideStashSpot.y, anchor: 'Stash inside the home' });
const snapWater = house.snapAnchor('water_collector', 150.2, -685.2);
assert.deepEqual(snapWater, { x: spot('inside-water').x, y: spot('inside-water').y,
  anchor: 'Water collector inside the home' });
const snapFire = house.snapAnchor('campfire', 147.8, -685.2);
assert.deepEqual(snapFire, { x: spot('inside-campfire').x, y: spot('inside-campfire').y,
  anchor: 'Campfire inside the home' });
const snapRack = house.snapAnchor('board_rack', 151.8, -681.2);
assert.deepEqual(snapRack, { x: spot('inside-board-rack').x, y: spot('inside-board-rack').y,
  anchor: 'Board rack inside the home' });
const snapPorchFire = house.snapAnchor('campfire', 154.8, -679.8);
assert.deepEqual(snapPorchFire, { x: spot('porch-campfire').x, y: spot('porch-campfire').y,
  anchor: 'Campfire on the porch' });
const snapPorchRack = house.snapAnchor('board_rack', 154.8, -681.2);
assert.deepEqual(snapPorchRack, { x: spot('porch-board-rack').x, y: spot('porch-board-rack').y,
  anchor: 'Board rack on the porch' });
const snapPorchStash = house.snapAnchor('stash', 154.7, -685.2);
assert.deepEqual(snapPorchStash, { x: spot('porch-stash').x, y: spot('porch-stash').y,
  anchor: 'Stash on the porch' });
const snapPorchWater = house.snapAnchor('water_collector', 154.7, -686.0);
assert.deepEqual(snapPorchWater, { x: spot('porch-water').x, y: spot('porch-water').y,
  anchor: 'Water collector on the porch' });
const snapRackCarport = house.snapAnchor('board_rack', 151.4, -689.5);
assert.ok(snapRackCarport && snapRackCarport.anchor === 'Board rack under the carport',
  'board rack carport anchor still works');
assert.ok(Math.abs(snapRackCarport.x - 151.4) < 1e-6 && Math.abs(snapRackCarport.y + 689.5) < 1e-6,
  'board rack carport anchor keeps its position');
assert.equal(house.snapAnchor('campfire', 100, -700), null, 'far aim does not snap to a home spot');

// ---- base system: placement, overlap, collision and save round-trip --------
const piecesData = JSON.parse(fs.readFileSync('data/game/base_pieces.json', 'utf8'));
const sitesData = JSON.parse(fs.readFileSync('data/game/base_sites.json', 'utf8'));
const site1205 = sitesData.sites.find((s) => s.id === spec.siteId);
assert.ok(site1205, '1205 base site data exists');
const store = new Map();
const storage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => { store.set(k, String(v)); },
  removeItem: (k) => { store.delete(k); },
};
const baseOpts = {
  THREE, scene: new THREE.Scene(), sampleGround: () => 0,
  sitesData: { sites: [site1205] }, piecesData, siteId: spec.siteId,
  storage, getPlayerPos: () => ({ x: 0, y: 0 }), outsidePad: 0.22,
  validateExtra: (type, cell, rot, c) => house.validatePlacement(type, cell, rot, c),
};
const base = createBaseSystem(baseOpts);
assert.equal(await base.ready, true, 'base data loads');
base.enter();
function place(type, x, y, rot) {
  const r = base.tryPlace(type, cellFor(x, y), rot ? 1 : 0);
  assert.equal(r.ok, true, type + ' @ ' + x + ',' + y + ' places: ' + (r.message || r.reason));
  return r;
}
place('workbench', 148, -683, 1);
place('bedroll', 150, -680, 0);
for (const s of interiorSpots) place(s.type, s.x, s.y, 0);
const badPorch = base.validate('workbench', cellFor(155, -680), 0);
assert.equal(badPorch.ok, false, 'workbench is rejected on the porch');
assert.equal(badPorch.reason, 'porch', 'porch pool refusal reaches the base validation');
const badSteps = base.validate('campfire', cellFor(154.5, -683), 0);
assert.equal(badSteps.ok, false, 'porch fixture on the steps is rejected');
assert.equal(badSteps.reason, 'porch-steps', 'steps refusal reaches the base validation');
for (const s of porchSpots) place(s.type, s.x, s.y, 0);
assert.equal(base.listPieces().length, 10, 'two grid fixtures + eight marked-spot fixtures placed');
const dup = base.tryPlace('stash', cellFor(insideStashSpot.x, insideStashSpot.y), 0);
assert.equal(dup.ok, false, 'second stash on the same spot is rejected');
assert.equal(dup.reason, 'overlap', 'duplicate spot overlaps the placed stash');
const cols = base.getCollisionRects();
for (const type of ['stash', 'water_collector', 'board_rack', 'workbench']) {
  assert.ok(cols.some((c) => c.type === type && c.solid), type + ' collides');
}
for (const type of ['campfire', 'bedroll']) {
  assert.ok(cols.some((c) => c.type === type && !c.solid), type + ' is walkthrough');
}
const saved = base.serialize();
assert.equal(saved.pieces.length, 10, 'serialize keeps all ten fixtures');
const base2 = createBaseSystem({ ...baseOpts, scene: new THREE.Scene() });
assert.equal(await base2.ready, true);
assert.equal(base2.load(saved).ok, true, 'saved fixture layout loads');
assert.equal(base2.listPieces().length, 10, 'all ten fixtures restore from the save');

console.log('PASS home interior: 0.5 m grid, walls, aisle, path, anchors, spots, porch, save, collisions');
