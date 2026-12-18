// VFX slice 2: instanced grass clumps (web/visual_dressing.js).
// Checks clump geometry gradient, wind/player-bend shader injection, fog,
// tier counts (tier 0 phone grass is one cheap draw), focus sorting and the
// per-frame uniform update. Run: node tests/js/vfx_grass_test.mjs
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import { register } from 'node:module';

const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const { createVisualDressing, GRASS_TIER_COUNT } = await import('../../web/visual_dressing.js');

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

// Long synthetic road so the grass cap fills; focus at the origin.
const scene = new THREE.Scene();
const town = {
  spawn: { x: 0, y: 0 },
  roads: [0, 12, -12, 24, -24, 36, -36, 48, -48, 60, -60].map(y => ({
    highway: 'residential', pts: [[-3000, y], [3000, y]],
  })),
  buildings: [],
  water: [],
};
const dressing = createVisualDressing({ scene, town, groundHeight: () => 0, quality: 2 });
const dbg2 = dressing.debug();
ok(dbg2.grass.tierCounts.join(',') === GRASS_TIER_COUNT.join(','), 'debug reports tier counts');
ok(GRASS_TIER_COUNT[0] > 0 && GRASS_TIER_COUNT[0] < GRASS_TIER_COUNT[2], 'tier 0 has a light grass crop');

let grass = null;
const meshes = [];
scene.traverse((o) => {
  if (o.isInstancedMesh) meshes.push(o);
  if (o.name === 'Dressing_grass') grass = o;
});
ok(grass && grass.isInstancedMesh, 'one instanced grass mesh exists');
const total = grass.userData.rswDressingMax;
const tierCount = (q) => Math.min(total, GRASS_TIER_COUNT[q]);
ok(total > GRASS_TIER_COUNT[1], 'synthetic town fills above the mid tier');
ok(dbg2.grass.count === total, 'tier 2 draws every grass clump');
const grassMeshes = meshes.filter(m => m.name === 'Dressing_grass');
ok(grassMeshes.length === 1, 'grass is a single draw call / single InstancedMesh');

// Geometry: 5 blades x 3 tris = 15 tris per clump; vertex colour base < tip.
const pos = grass.geometry.getAttribute('position');
const col = grass.geometry.getAttribute('color');
ok(pos && pos.count === 45, '5 two-segment blades per clump (45 verts)');
ok(col && col.count === 45, 'per-vertex colour gradient attribute present');
ok(col.getX(0) < col.getX(2) && col.getX(2) < col.getX(8), 'blade runs dark base -> mid -> light tip');
ok(col.getX(0) > 0 && col.getX(8) > 1, 'tip is brighter than the base');
ok(grass.material.vertexColors === true, 'grass material uses vertex colours');
ok(grass.material.fog === true, 'grass material fades with scene fog');
ok(typeof grass.material.onBeforeCompile === 'function', 'wind shader hook installed');
ok(typeof grass.material.customProgramCacheKey === 'function'
  && grass.material.customProgramCacheKey().includes('grass'), 'stable program cache key');

// Shader injection: wind clock, instance world position and 2.5 m player push.
const fake = {
  uniforms: {},
  vertexShader: 'void main() {\n#include <common>\n#include <begin_vertex>\n}',
};
grass.material.onBeforeCompile(fake);
ok(fake.uniforms.uGrassTime && fake.uniforms.uGrassPlayer, 'shader uniforms wired');
ok(fake.vertexShader.includes('uniform float uGrassTime;'), 'wind time uniform declared');
ok(fake.vertexShader.includes('uniform vec3 uGrassPlayer;'), 'player uniform declared');
ok(fake.vertexShader.includes('instanceMatrix[3]'), 'wind phase uses instance world position');
ok(fake.vertexShader.includes('sin(uGrassTime'), 'wind moves blades over time');
ok(fake.vertexShader.includes('smoothstep(0.15, 2.5'), 'player bend radius is 2.5 m');
ok(fake.vertexShader.includes('transformed.y -='), 'pushed blades dip their tips');
ok(!/void\s+main/.test(fake.vertexShader.slice(fake.vertexShader.indexOf('#include <begin_vertex>'))),
  'no stray duplicate entry point');

// Per-frame update: no allocation, clock advances, player maps y -> world -z.
const uT = fake.uniforms.uGrassTime;
const uP = fake.uniforms.uGrassPlayer;
dressing.update(0.1, null, { x: 10, y: 20 });
ok(Math.abs(uT.value - 0.1) < 1e-6, 'wind clock advances');
ok(uP.value.x === 10 && uP.value.y === 0 && uP.value.z === -20, 'player world position mirrors map y');
dressing.update(0.05, null);
ok(Math.abs(uT.value - 0.15) < 1e-6, 'wind keeps running without player argument');
ok(uP.value.x === 10 && uP.value.z === -20, 'player position holds when omitted');

// Focus sorting: tier prefixes show the clumps nearest the start area.
const m = new THREE.Matrix4();
const distAt = (i) => {
  grass.getMatrixAt(i, m);
  const x = m.elements[12], z = m.elements[14];
  return Math.hypot(x, z);
};
ok(distAt(0) <= distAt(total - 1), 'grass is ordered nearest-focus first');
ok(distAt(tierCount(0) - 1) <= distAt(total - 1),
  'tier 0 prefix is tighter to focus than the full set');

// Player-following grid: the grass focus moves with the player (or camera)
// and the drawn clumps stay local around them on both tiers, even far from
// the start focus. The recenter keeps clumps on their fixed world tiles.
const followed = dressing.debug().grass;
ok(Math.abs(followed.focus.x - 10) < 1e-6 && Math.abs(followed.focus.y - 20) < 1e-6,
  'grass focus follows the player after an 8 m move');
ok(followed.nearest !== null && followed.nearest <= 16,
  'nearest drawn clump stays within one 16 m tile after moving');
ok(followed.farthest !== null && followed.farthest <= 220,
  'full field stays local around the moved player');
dressing.setQuality(0);
dressing.update(0.05, null, { x: 900, y: 700 });
const far = dressing.debug().grass;
ok(far.focus.x === 900 && far.focus.y === 700, 'tier 0 grid recenters far from spawn');
ok(far.count === tierCount(0), 'tier 0 keeps its 260 clump crop after recenter');
ok(far.nearest !== null && far.nearest <= 16, 'tier 0 has a clump near the player 3 km away');
ok(far.farthest !== null && far.farthest <= 90, 'tier 0 crop stays tight around the player');
// Camera-only update also recenters (used before a player argument exists).
dressing.update(0.05, { position: { x: 1200, y: 5, z: -950 } });
const cam = dressing.debug().grass;
ok(cam.focus.x === 1200 && cam.focus.y === 950, 'grass grid follows the camera when no player is given');
ok(cam.count === tierCount(0), 'camera recenter keeps the tier 0 clump count');
dressing.setQuality(2);
const regrown = dressing.debug().grass;
ok(regrown.count === tierCount(2) && regrown.built === tierCount(2),
  'tier 2 restores the full local field after a tier 0 recenter');
dressing.update(0.05, null, { x: 10, y: 20 });

// Tier 0: light phone grass, one draw, every other prop hidden as before.
ok(dressing.setQuality(0) === 0, 'quality 0 accepted');
const dbg0 = dressing.debug();
ok(dbg0.grass.count === tierCount(0), 'tier 0 draws the light grass crop');
ok(dbg0.drawCalls === 1, 'tier 0 dressing is one draw call (grass only)');
ok(dbg0.triangles === tierCount(0) * 15, 'tier 0 grass triangle count matches 15 tris per clump');
ok(dbg0.triangles <= 4500, 'tier 0 grass stays under 4.5k tris');
ok(dbg0.counts.grass === tierCount(0) && !dbg0.counts.flowers, 'other dressing stays hidden at tier 0');

// Tier 1: mid crop; tier 2 restores everything.
dressing.setQuality(1);
const dbg1 = dressing.debug();
ok(dbg1.grass.count === tierCount(1), 'tier 1 draws the mid grass crop');
ok(dbg1.drawCalls > 1, 'tier 1 restores the other dressing props');
dressing.setQuality(2);
const dbg2b = dressing.debug();
ok(dbg2b.grass.count === tierCount(2), 'tier 2 restores all grass');
ok(dbg2b.drawCalls === dbg2.drawCalls, 'tier 2 draw calls match the boot count');

// Quality changes never add lights or remove the grass mesh.
let lights = 0;
scene.traverse((o) => { if (o.isLight) lights += 1; });
ok(lights === 0, 'grass adds no lights');
dressing.setQuality(0);
ok(grass.visible === true && grass.count === tierCount(0), 'grass stays visible at tier 0');
dressing.dispose();

console.log(`vfx_grass_test PASS (${checks} checks)`);
