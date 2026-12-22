// Century overgrowth slices 1+2+3+4: forest, reclaim, debris/litter/crack grass, caps, clearances.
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
ok(d0.drawCalls === 11, 'eleven instanced draw calls (shade pools own transparent mesh)');
ok(d0.counts.moss > 0, 'wall/car moss present: ' + d0.counts.moss);
ok(d0.counts.roof > 0, 'roof caps/moss present: ' + d0.counts.roof);
ok(d0.counts.grass > 0, 'foundation/car/sign grass present: ' + d0.counts.grass);
ok(d0.counts.log > 0, 'fallen logs present: ' + d0.counts.log);
ok(d0.counts.snag > 0, 'dead snags present: ' + d0.counts.snag);
ok(d0.tris < 85000, 'phone tris bounded (forest+reclaim): ' + d0.tris);
ok(d0.counts.litter > 0, 'leaf litter present: ' + d0.counts.litter);
ok(d0.counts.debris > 0, 'fallen branches/debris present: ' + d0.counts.debris);
ok(d0.counts.rubble > 0, 'stones/rubble present: ' + d0.counts.rubble);
// Worst-case phone census: caps x geometry tris, at/below slice 2.
{
  const geoTris = {};
  scene.traverse(o => { if (o.isInstancedMesh) geoTris[o.name.replace('Overgrowth_', '')] = o.geometry.getAttribute('position').count / 3; });
  const kindGeo = { mature: 'matureA', sapling: 'sapling', brush: 'brush', vine: 'vine', log: 'log', snag: 'snag', moss: 'moss', roof: 'roof', grass: 'grass', litter: 'roof', debris: 'log', rubble: 'moss', shade: 'shade' };
  let census = 0;
  for (const [k, g] of Object.entries(kindGeo)) census += OVERGROWTH_TIERS[k][0] * geoTris[g];
  ok(census <= 80780, 'phone census at/below slice 2 worst 80780: ' + census);
  console.log('phone census caps x geo tris =', census);
}

// No mature trunk on asphalt or on the 1205 lot; check instance positions.
const meshes = [];
scene.traverse(o => { if (o.isInstancedMesh) meshes.push(o); });
ok(meshes.length === 11, 'eleven instanced meshes in scene');
const m4 = new THREE.Matrix4(), v = new THREE.Vector3();
for (const mesh of meshes) {
  if (!mesh.name.startsWith('Overgrowth_mature')) continue;
  for (let i = 0; i < mesh.count; i++) {
    mesh.getMatrixAt(i, m4); v.setFromMatrixPosition(m4);
    ok(Math.hypot(v.x - 154, -v.z + 683) > 17, 'mature clear of 1205 lot');
    ok(Math.hypot(v.x - 26, -v.z + 630) > 12, 'mature clear of spawn');
    ok(Math.hypot(v.x - 2317.7, -v.z - 2553.1) > 15, 'mature clear of town story pad');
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
    const col = mesh.instanceColor ? new THREE.Color().fromBufferAttribute(mesh.instanceColor, i) : null;
    const isLitter = mesh.name.endsWith('roof') && col && col.r > 1.18;
    const isShade = false; // shade pools moved to their own mesh (checked below)
    if (!mesh.name.endsWith('grass') && !isLitter && !isShade)
      ok(Math.hypot(v.x - 154, -v.z + 683) > 17, mesh.name + ' clear of 1205 lot');
    if (mesh.name.endsWith('grass')) ok(v.y < 0.2, 'grass seated low at foundations');
    if (mesh.name.endsWith('roof') && !isLitter && !isShade) ok(v.y > 2.5 && v.y < 7, 'roof dressing at roof height: ' + v.y);
    if (isShade) ok(v.y < 0.35, 'shade pool on the ground: ' + v.y);
    if (isLitter) {
      ok(v.y < 0.2, 'litter on the ground: ' + v.y);
      ok(Math.hypot(v.x - 154, -v.z + 683) > 6.5, 'litter clear of 1205 lot');
      ok(Math.hypot(v.x - 26, -v.z + 630) > 4.5, 'litter clear of spawn lot');
    }
  }
}
// Slice 3 road discipline vs the test road (residential, 6.5 m wide):
// crack grass off the driving line, litter out of the road centre,
// debris/rubble off the asphalt entirely. Slice-3 items are identified
// by their instance-colour markers.
og.update(0.016, null, { x: 26, y: -630 });
{
  const roadPts = town.roads[0].pts;
  const distRoad = (x, y) => {
    let best = Infinity;
    for (let j = 0; j < roadPts.length - 1; j++) {
      const [ax, ay] = roadPts[j], [bx, by] = roadPts[j + 1];
      const dx = bx - ax, dy = by - ay, len2 = dx * dx + dy * dy;
      let t = len2 ? ((x - ax) * dx + (y - ay) * dy) / len2 : 0;
      t = Math.min(1, Math.max(0, t));
      best = Math.min(best, Math.hypot(x - (ax + dx * t), y - (ay + dy * t)));
    }
    return best;
  };
  let crack = 0, litter = 0, debris = 0, rubble = 0, edgeMoss = 0;
  // S4 ragged edge: the test road is residential, 6.5 m wide, white line
  // outer edge at 3.25 - 0.21 = 3.04 m; crack grass and edge moss must sit
  // at least 0.6 m outside it: >= 3.64 m from the centreline.
  const whiteOuter = 6.5 / 2 + 0.39 - 0.005;
  for (const mesh of meshes) {
    for (let i = 0; i < mesh.count; i++) {
      mesh.getMatrixAt(i, m4); v.setFromMatrixPosition(m4);
      const col = mesh.instanceColor ? new THREE.Color().fromBufferAttribute(mesh.instanceColor, i) : null;
      if (!col) continue;
      const d = distRoad(v.x, -v.z);
      if (mesh.name.endsWith('grass') && col.r > 1.04) {
        crack++;
        ok(d >= 1.7, 'crack grass keeps the 1.7 m centreline rule: ' + d);
        ok(d >= whiteOuter, 'crack grass sits >= 0.6 m outside the painted white line: ' + d);
      }
      if (mesh.name.endsWith('moss') && Math.abs(col.r - 0.72) < 0.001 && Math.abs(col.b - 0.68) < 0.001) {
        edgeMoss++;
        ok(d >= whiteOuter, 'edge moss sits >= 0.6 m outside the painted white line: ' + d);
      }
      if (mesh.name.endsWith('roof') && col.r > 1.18) { litter++; ok(d >= 2.0, 'litter out of road centre: ' + d); }
      if (mesh.name.endsWith('log') && col.r > 1.03 && col.r < 1.1) { debris++; ok(d > 3.6, 'debris off asphalt: ' + d); }
      if (mesh.name.endsWith('moss') && col.r > 2.0) { rubble++; ok(d > 3.4, 'rubble off asphalt: ' + d); }
    }
  }
  ok(crack > 0, 'crack grass instances found: ' + crack);
  ok(edgeMoss > 0, 'road-edge moss instances found: ' + edgeMoss);
  ok(litter > 0, 'litter instances found: ' + litter);
  ok(debris > 0, 'debris instances found: ' + debris);
  ok(rubble > 0, 'rubble instances found: ' + rubble);
}
// Late placement arrival rebuilds without error (game.js fetch order).
og.update(0.016, null, { x: 26, y: -630 });
og.setPlacement(null);
ok(og.debug().counts.grass >= 0, 'setPlacement(null) safe');
og.setPlacement(placement);
ok(og.debug().counts.grass > 0, 'setPlacement restores car/sign grass');
ok(og.debug().counts.shade > 0, 'shade pools present: ' + og.debug().counts.shade);
ok(og.canopyAt(26, -630) >= 0 && og.canopyAt(26, -630) <= 1, 'canopyAt bounded at spawn');
ok(Array.isArray(og.nearbyMature(26, -630, 22)), 'nearbyMature returns the active trunks near spawn');
ok(Array.isArray(og.nearbyLensTrees(26, -630, 22)), 'nearbyLensTrees returns crowns that can bury the chase lens');
ok(og.nearbyLensTrees(26, -630, 22).some((t) => t.kind === 'sapling' || t.kind === 'mature' || t.kind === 'snag'),
  'nearbyLensTrees tags saplings, snags, and mature trunks');
ok(og.canopyAt(5000, 5000) < 0.05, 'canopyAt ~0 far from active forest');
// Shade fix: feathered-alpha transparent discs, smaller than slice 4,
// centres kept out of the driving line (test road half-width 3.25 m,
// so centre distance >= 3.25 - 1.4 = 1.85 m from centreline).
{
  const shadeMesh = meshes.find(m => m.name === 'Overgrowth_shade');
  ok(!!shadeMesh, 'shade mesh present');
  ok(shadeMesh.material.transparent === true, 'shade material transparent');
  ok(shadeMesh.material.depthWrite === false, 'shade material no depth write');
  const colAttr = shadeMesh.geometry.getAttribute('color');
  ok(colAttr.itemSize === 4, 'shade geometry RGBA vertex colours');
  let maxA = 0, minA = 1;
  for (let i = 0; i < colAttr.count; i++) { const a = colAttr.getW(i); maxA = Math.max(maxA, a); minA = Math.min(minA, a); }
  ok(maxA <= 0.55 && minA === 0, 'shade alpha feathers to zero at rim: ' + maxA + '/' + minA);
  ok(shadeMesh.geometry.getAttribute('position').count / 3 === 24, 'shade pool 24 tris (census unchanged)');
  const roadPts = town.roads[0].pts;
  const distRoad = (x, y) => {
    let best = Infinity;
    for (let j = 0; j < roadPts.length - 1; j++) {
      const [ax, ay] = roadPts[j], [bx, by] = roadPts[j + 1];
      const dx = bx - ax, dy = by - ay, len2 = dx * dx + dy * dy;
      let t = len2 ? ((x - ax) * dx + (y - ay) * dy) / len2 : 0;
      t = Math.min(1, Math.max(0, t));
      best = Math.min(best, Math.hypot(x - (ax + dx * t), y - (ay + dy * t)));
    }
    return best;
  };
  const sc = new THREE.Vector3();
  ok(shadeMesh.count > 0, 'shade instances present: ' + shadeMesh.count);
  for (let i = 0; i < shadeMesh.count; i++) {
    shadeMesh.getMatrixAt(i, m4); v.setFromMatrixPosition(m4);
    sc.setFromMatrixScale(m4);
    ok(v.y < 0.35, 'shade pool on the ground: ' + v.y);
    ok(sc.x <= 3.8, 'shade pool smaller than slice 4 bands: ' + sc.x);
    ok(distRoad(v.x, -v.z) >= 1.8, 'shade centre out of driving line: ' + distRoad(v.x, -v.z));
  }
}
og.dispose();
console.log('overgrowth_test: ' + checks + ' checks passed', JSON.stringify({ d0: d0.counts, tris0: d0.tris, d2: d2.counts, tris2: d2.tris }));
