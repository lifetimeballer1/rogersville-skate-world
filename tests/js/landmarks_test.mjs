// Exterior Game Bible landmarks: placement, bounds, draw-call budget.
// Run: node tests/js/landmarks_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  HELP_SITE, NATHAN_SITE, DELLA_SITE, HOME_SITE,
} from '../../web/story_state.js';
import {
  LANDMARK_SITES, LANDMARK_IDS, LANDMARK_DRAW_BUDGET, LANDMARK_TRI_BUDGET,
  LANDMARK_INK, LANDMARK_SIGN_CARDS, landmarkPlacements, landmarkBounds, landmarkDrawPlan,
  buildLandmarkGeometry, createLandmarks,
} from '../../web/landmarks.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks += 1; assert.equal(a, b, msg); };
const src = readFileSync(new URL('../../web/landmarks.js', import.meta.url), 'utf8');
const dressing = readFileSync(new URL('../../web/world_dressing.js', import.meta.url), 'utf8');

ok(src.includes("from './three.module.js'"), 'vendored three');
ok(!src.includes('house_interior') && !src.includes('interior_'), 'no interior modules');
ok(!src.includes('AudioContext') && !src.includes('createOscillator'), 'no audio');
ok(!src.includes('new THREE.PointLight') && !src.includes('new THREE.SpotLight'), 'no new lights');
ok(dressing.includes("from './landmarks.js'"), 'world dressing loads landmarks');

eq(LANDMARK_SITES.nathan.x, NATHAN_SITE.x, 'nathan x matches story_state');
eq(LANDMARK_SITES.nathan.y, NATHAN_SITE.y, 'nathan y matches story_state');
eq(LANDMARK_SITES.della.x, DELLA_SITE.x, 'della x matches story_state');
eq(LANDMARK_SITES.della.y, DELLA_SITE.y, 'della y matches story_state');
eq(LANDMARK_SITES.home.x, HOME_SITE.x, 'home x matches story_state');
eq(LANDMARK_SITES.home.y, HOME_SITE.y, 'home y matches story_state');
eq(LANDMARK_SITES.help.x, HELP_SITE.x, 'help x matches story_state');
eq(LANDMARK_SITES.help.y, HELP_SITE.y, 'help y matches story_state');
eq(NATHAN_SITE.x, 2359.7, 'canon nathan x (moved 8 m east in Slice 3: old 2351.7 sat inside retail footprint osm/way/642669449)');
eq(DELLA_SITE.x, 2289.7, 'canon della x');
eq(HOME_SITE.x, 154, 'canon home x');
eq(HELP_SITE.x, 420, 'canon help x');

const placed = landmarkPlacements();
eq(placed.length, 4, 'four exterior landmarks');
for (const p of placed) {
  const b = landmarkBounds(p.id);
  ok(b && p.x >= b.minX && p.x <= b.maxX && p.y >= b.minY && p.y <= b.maxY,
    `${p.id} origin sits inside its bounds`);
  ok(p.radius >= 8 && p.height > 1, `${p.id} has a readable silhouette envelope`);
}

const plan = landmarkDrawPlan();
ok(plan.drawCalls <= LANDMARK_DRAW_BUDGET, `draw plan ${plan.drawCalls} <= ${LANDMARK_DRAW_BUDGET}`);
eq(plan.signCards, 1, 'sign atlas is one batched mesh');
eq(plan.drawCalls, 6, 'four sites + glow + signs');
eq(LANDMARK_SIGN_CARDS.length, 5, 'five readable sign faces');
for (const card of LANDMARK_SIGN_CARDS) {
  const site = LANDMARK_SITES[card.id];
  ok(site, `${card.atlas} belongs to a canon site`);
  ok(Math.hypot(card.lx, card.lz) <= site.radius, `${card.atlas} sits inside ${card.id} radius`);
}

let tris = 0;
const ink = new THREE.Color(LANDMARK_INK);
for (const id of LANDMARK_IDS) {
  const g = buildLandmarkGeometry(id);
  const pos = g.getAttribute('position');
  const col = g.getAttribute('color');
  ok(pos && pos.count > 24, `${id} has silhouette geometry (${pos.count} verts)`);
  ok(col && col.count === pos.count, `${id} carries vertex colour`);
  ok(g.groups.length === 2, `${id} keeps an ink hull group`);
  g.computeBoundingBox();
  const bb = g.boundingBox;
  const site = LANDMARK_SITES[id];
  ok(bb.max.y - bb.min.y <= site.height + 1.5, `${id} height stays inside envelope`);
  ok(Math.max(Math.abs(bb.min.x), Math.abs(bb.max.x), Math.abs(bb.min.z), Math.abs(bb.max.z))
    <= site.radius + 0.5, `${id} footprint stays inside radius`);
  let inkVerts = 0;
  for (let i = 0; i < col.count; i++) {
    if (Math.abs(col.getX(i) - ink.r) < 0.01
        && Math.abs(col.getY(i) - ink.g) < 0.01
        && Math.abs(col.getZ(i) - ink.b) < 0.01) inkVerts += 1;
  }
  ok(inkVerts > 12, `${id} has ink outline verts (${inkVerts})`);
  tris += Math.floor(pos.count / 3);
}
ok(tris <= LANDMARK_TRI_BUDGET, `landmark tris ${tris} <= ${LANDMARK_TRI_BUDGET}`);

const scene = new THREE.Scene();
const layer = createLandmarks({
  scene, groundHeight: () => 1.5, quality: 1,
});
ok(scene.children.includes(layer.group), 'group added to scene');
eq(layer.group.children.filter(o => o.name && o.name.startsWith('landmark-') && o.isMesh && !o.isInstancedMesh).length, 4,
  'one mesh per site');
const nathan = layer.group.getObjectByName('landmark-nathan');
ok(nathan && Math.abs(nathan.position.x - 2359.7) < 1e-6, 'nathan seated at canon x');
ok(nathan && Math.abs(nathan.position.z + NATHAN_SITE.y) < 1e-6, 'nathan seated at canon y');
ok(nathan && Math.abs(nathan.position.y - 1.5) < 1e-6, 'nathan uses ground height');
layer.setNight(1);
layer.update({ x: 154, y: -683 }, 0.016);
const dbgNight = layer.debug();
ok(dbgNight.drawCalls <= LANDMARK_DRAW_BUDGET, `night draws ${dbgNight.drawCalls} within budget`);
ok(LANDMARK_DRAW_BUDGET <= 10, 'landmark draw budget stays phone-small');
ok(dbgNight.triangles <= LANDMARK_TRI_BUDGET, 'runtime triangle budget');
layer.setNight(0);
const dbgDay = layer.debug();
ok(dbgDay.drawCalls <= 4, `day draws stay at the four opaque sites (${dbgDay.drawCalls})`);
layer.dispose();
ok(!scene.children.includes(layer.group), 'dispose removes the group');

console.log(`landmarks_test: ${checks} checks passed`);
