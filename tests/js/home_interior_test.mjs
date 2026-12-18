// Starter-home interior placement: 0.5 m grid, wall/aisle checks, clear 0.8 m
// path, and anchors. Run by pytest.
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  createBaseHouseSite, HOME_1205_HOUSE_SPEC, HOME_INTERIOR_TYPES,
  homeInteriorBounds, homeInteriorAisle,
} from '../../web/base_house_site.js';

const house = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), spec: HOME_1205_HOUSE_SPEC,
});
const spec = HOME_1205_HOUSE_SPEC;
const inner = homeInteriorBounds(spec);
const aisle = homeInteriorAisle(spec);
const origin = spec.origin_m;
const DIMS = { workbench: [2, 1], bedroll: [2, 1], stash: [1, 1] };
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

assert.deepEqual([...HOME_INTERIOR_TYPES], ['workbench', 'bedroll', 'stash']);
assert.ok(inner.x0 > spec.body.x0 && inner.x1 < spec.body.x1, 'wall inner faces inset');
assert.ok(aisle.x1 <= inner.x1 + 1e-9 && aisle.y1 - aisle.y0 >= 1.2 - 1e-9, '1.2 m front aisle');

const workbench = { type: 'workbench', cell: cellFor(148, -683), rot: 1 };
const bed = { type: 'bedroll', cell: cellFor(150, -680), rot: 0 };
const stash = { type: 'stash', cell: cellFor(151.5, -680.5), rot: 0 };
assert.equal(check('workbench', 148, -683, 1), null, 'workbench fits inside the west wall');
assert.equal(check('bedroll', 150, -680, 0), null, 'bed fits inside the north wall');
assert.equal(check('stash', 151.5, -680.5, 0), null, 'stash fits inside the room');
assert.equal(check('bedroll', 150, -680, 0, [workbench]), null, 'bed keeps a clear path past the workbench');
assert.equal(check('stash', 151.5, -680.5, 0, [workbench, bed]), null,
  'all three fixtures keep a clear 0.8 m path from the door');

const wall = check('bedroll', 152.8, -683, 0);
assert.equal(wall && wall.reason, 'interior-wall', 'fixture overlapping the east wall is rejected');
const blockedAisle = check('stash', 152, -683, 0);
assert.equal(blockedAisle && blockedAisle.reason, 'interior-aisle', 'front-door aisle stays clear');
const wrongType = check('campfire', 150, -683, 0);
assert.equal(wrongType && wrongType.reason, 'house', 'only workbench, bedroll and stash go inside');
assert.equal(house.validatePlacement('workbench', cellFor(150, -683), 0, {
  ...ctx([]), site: { id: 'lee-st-house' },
}), null, 'other base sites ignore the starter-house interior');

const snapInside = house.snapAnchor('workbench', 147.3, -683.2);
assert.deepEqual(snapInside, { x: 147.5, y: -683, anchor: 'Inside the home' });
const snapCarport = house.snapAnchor('workbench', 150, -689);
assert.ok(snapCarport && snapCarport.anchor === 'Workbench under the carport', 'carport anchor still works');

console.log('PASS home interior: 0.5 m grid, walls, aisle, path, anchors');