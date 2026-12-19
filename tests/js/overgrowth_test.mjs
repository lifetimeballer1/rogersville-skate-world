// Century overgrowth slices 1+2: forest, reclaim dressing, caps, clearances.
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import { register } from 'node:module';
const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const { createOvergrowth, OVERGROWTH_TIERS } = await import('../../web/overgrowth.js');
let checks = 0;
const ok = (c, m) => { checks += 1; assert.ok(c, m); };

const scene = new THREE.Scene();
const town = {
  spawn: { x: 26, y: -630 },
  roads: [{ highway: 'residential', pts: [[26, -900], [60, -650], [154, -683], [400, -600]] }],
  buildings: [
    [[140, -697], [168, -697], [168, -669], [140, -669]],
    [[-40, -660], [-10, -660], [-10, -635], [-40, -635]],
    [[200, -640], [230, -640], [230, -615], [200, -615]],
  ],
  water: [],
};
const placement = {
  parked_cars: [
    { anchor: [90, -640], heading_deg: 30 },
    { anchor: [210, -655], heading_deg: 100 },
    { anchor: [-80, -600], heading_deg: 0 },
  ],
  street_signs: [
    { anchor: [70, -648] }, { anchor: [190, -630] }, { anchor: [-30, -615] },
  ],
};
const og = createOvergrowth({ scene, town, groundHeight: () => 0, quality: 0, placement });
const d0 = og.debug();
ok(d0.counts.mature > 90, 'mature forest present at phone tier: ' + d0.counts.mature);
ok(d0.counts.sapling > 90, 'saplings present: ' + d0.counts.sapling);
ok(d0.counts.brush > 140, 'brush present: ' + d0.counts.brush);
ok(d0.counts.vine > 0, 'wall vines present: ' + d0.counts.vine);
for (const k of Object.keys(OVERGROWTH_TIERS))
  ok(d0.counts[k] <= OVERGROWTH_TIERS[k][0], k + ' within phone cap');
ok(d0.drawCalls === 10, 'ten instanced draw calls (7 forest + moss/roof/grass)');
ok(d0.counts.moss > 0, 'wall/car moss present: ' + d0.counts.moss);
ok(d0.counts.roof > 0, 'roof caps/moss present: ' + d0.counts.roof);
ok(d0.counts.grass > 0, 'foundation/car/sign grass present: ' + d0.counts.grass);
ok(d0.counts.log > 0, 'fallen logs present: ' + d0.counts.log);
ok(d0.counts.snag > 0, 'dead snags present: ' + d0.counts.snag);
ok(d0.tris < 85000, 'phone tris bounded (forest+reclaim): ' + d0.tris);

// No mature trunk on asphalt or on the 1205 lot; check instance positions.
const meshes = [];
scene.traverse(o => { if (o.isInstancedMesh) meshes.push(o); });
ok(meshes.length === 10, 'ten instanced meshes in scene');
const m4 = new THREE.Matrix4(), v = new THREE.Vector3();
for (const mesh of meshes) {
  if (!mesh.name.startsWith('Overgrowth_mature')) continue;
  for (let i = 0; i < mesh.count; i++) {
    mesh.getMatrixAt(i, m4); v.setFromMatrixPosition(m4);
    ok(Math.hypot(v.x - 154, -v.z + 683) > 17, 'mature clear of 1205 lot');
    ok(Math.hypot(v.x - 26, -v.z + 630) > 12, 'mature clear of spawn');
  }
}
og.setQuality(2);
const d2 = og.debug();
ok(d2.counts.mature >= d0.counts.mature, 'desktop tier denser or equal');
ok(d2.tris < 260000, 'desktop tris bounded: ' + d2.tris);
// Recenter town-wide: moving far rebuilds around new centre.
og.update(0.016, null, { x: 900, y: -200 });
ok(Math.hypot(og.debug().center.x - 900, og.debug().center.y + 200) < 1, 'recenters with player');
// Reclaim keeps off the home lots: no roof/moss instance within 17 m of
// 1205, and grass stays low everywhere (doors readable).
for (const mesh of meshes) {
  if (!/Overgrowth_(roof|moss|grass)/.test(mesh.name)) continue;
  for (let i = 0; i < mesh.count; i++) {
    mesh.getMatrixAt(i, m4); v.setFromMatrixPosition(m4);
    if (!mesh.name.endsWith('grass'))
      ok(Math.hypot(v.x - 154, -v.z + 683) > 17, mesh.name + ' clear of 1205 lot');
    if (mesh.name.endsWith('grass')) ok(v.y < 0.2, 'grass seated low at foundations');
    if (mesh.name.endsWith('roof')) ok(v.y > 2.5 && v.y < 7, 'roof dressing at roof height: ' + v.y);
  }
}
// Late placement arrival rebuilds without error (game.js fetch order).
og.update(0.016, null, { x: 26, y: -630 });
og.setPlacement(null);
ok(og.debug().counts.grass >= 0, 'setPlacement(null) safe');
og.setPlacement(placement);
ok(og.debug().counts.grass > 0, 'setPlacement restores car/sign grass');
og.dispose();
console.log('overgrowth_test: ' + checks + ' checks passed', JSON.stringify({ d0: d0.counts, tris0: d0.tris, d2: d2.counts, tris2: d2.tris }));
