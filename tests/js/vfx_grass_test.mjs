// Tall grass clumps are owned by web/world_dressing.js (one grass system).
// Checks clump geometry gradient, wind/player-bend shader injection, fog,
// frustum culling, tier caps, 25 m rebuild gate, update ranges and the
// evicting tile cache. Run: node tests/js/vfx_grass_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  GRASS_TIER_COUNTS, GRASS_RADIUS_M, GRASS_REBUILD_M, GRASS_CELL_M,
  GRASS_PALETTE, buildGrassGeometry, generateGrassCell, createWorldDressing,
} from '../../web/world_dressing.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks += 1; assert.equal(a, b, msg); };

// Geometry: 3 blades per cluster, tall 4 per cluster / dry 3 per cluster.
for (const kind of ['tall', 'dry']) {
  const g = buildGrassGeometry(kind);
  const pos = g.getAttribute('position');
  const col = g.getAttribute('color');
  const tris = pos.count / 3;
  ok(tris >= 18 && tris <= 60, `${kind} clump is a low-poly blade cluster (${tris} tris)`);
  ok(col && col.count === pos.count, `${kind} carries base/mid/tip vertex colours`);
  const base = new THREE.Color(GRASS_PALETTE[kind].base);
  const tip = new THREE.Color(GRASS_PALETTE[kind].tip);
  let hasBase = false, hasTip = false;
  for (let i = 0; i < col.count; i++) {
    if (Math.abs(col.getX(i) - base.r) < 0.002) hasBase = true;
    if (Math.abs(col.getX(i) - tip.r) < 0.002) hasTip = true;
  }
  ok(hasBase && hasTip, `${kind} runs dark base -> light tip`);
}
// S4 wildflowers: the tall clump geometry carries 6 white/cream blossom
// diamonds (aDot) inside the same 48-tri budget; the material collapses them
// on plain instances through the per-instance aFlower attribute (no second
// draw call, no texture).
{
  const tg = buildGrassGeometry('tall');
  const dg = buildGrassGeometry('dry');
  eq(tg.getAttribute('position').count / 3, 48, 'tall clump stays 48 tris (36 blade + 12 blossom)');
  ok(dg.getAttribute('position').count / 3 <= 48, 'dry clump stays within its old tri budget');
  const ad = tg.getAttribute('aDot');
  ok(!!ad && ad.count === tg.getAttribute('position').count, 'tall clump carries a per-vertex aDot flag');
  let dotVerts = 0;
  for (let i = 0; i < ad.count; i++) if (ad.getX(i) > 0.5) dotVerts++;
  eq(dotVerts, 36, '6 blossom diamonds x 2 tris x 3 verts = 36 dot vertices');
  const tc = tg.getAttribute('color');
  let cream = false;
  const creamCol = new THREE.Color('#F6F1E2');
  for (let i = 0; i < tc.count; i++) if (Math.abs(tc.getX(i) - creamCol.r) < 0.002) cream = true;
  ok(cream, 'blossoms carry the cream-white vertex colour');
  const tallPal = GRASS_PALETTE.tall;
  eq(tallPal.base, '#465A4A', 'tall base is deep sage');
  eq(tallPal.mid, '#5F6F5A', 'tall mid is moss');
  eq(tallPal.tip, '#8A9A7B', 'tall tip is light sage');
  eq(tallPal.dryTip, '#A09468', 'tall dry tip is straw');
}
ok(GRASS_TIER_COUNTS.tall[0] > 0 && GRASS_TIER_COUNTS.tall[0] < GRASS_TIER_COUNTS.tall[2],
  'tier 0 has a light tall crop');
ok(GRASS_TIER_COUNTS.dry[0] > 0 && GRASS_TIER_COUNTS.dry[0] < GRASS_TIER_COUNTS.dry[2],
  'tier 0 has a light dry crop');

// Runtime with the real frozen layout.
const town = JSON.parse(readFileSync(new URL('../../town.json', import.meta.url), 'utf8'));
const layout = JSON.parse(readFileSync(new URL('../../data/game/layout_corridor.json', import.meta.url), 'utf8'));
const scatter = JSON.parse(readFileSync(new URL('../../data/game/zone_scatter.json', import.meta.url), 'utf8'));
const placement = JSON.parse(readFileSync(new URL('../../data/game/placement.json', import.meta.url), 'utf8'));
const scene = new THREE.Scene();
let reseatFn = null;
const authority = {
  height: () => 0,
  register: (fn) => { reseatFn = fn; return () => { reseatFn = null; }; },
};
const wd = createWorldDressing({
  scene, town, layout, scatter, placement, groundAuthority: authority, quality: 2,
});
wd.update({ x: 2352, y: -2518 }, 0.016); // strip anchor, dense grass
const grass = [];
scene.traverse(o => { if (o.isInstancedMesh && o.name.includes('world-dressing-grass')) grass.push(o); });
eq(grass.length, 2, 'one InstancedMesh per grass kind (tall, dry)');
const tall = grass.find(m => m.name.includes('tall'));
const dry = grass.find(m => m.name.includes('dry'));
ok(tall && dry, 'tall and dry meshes exist');
for (const m of [tall, dry]) {
  ok(m.isInstancedMesh, `${m.name} is instanced`);
  ok(m.frustumCulled === true, `${m.name} is frustum culled`);
  ok(m.instanceMatrix.usage === THREE.DynamicDrawUsage, `${m.name} uses a dynamic instance buffer`);
  ok(m.material.vertexColors === true, `${m.name} uses vertex colours`);
  ok(m.material.fog === true, `${m.name} fades with scene fog`);
  ok(m.material.customProgramCacheKey().includes('world-grass'), `${m.name} has a stable program cache key`);
}
// Wind shader: wind clock, player push and 2.5 m bend radius.
const fake = { uniforms: {}, vertexShader: 'void main() {\n#include <common>\n#include <begin_vertex>\n}', fragmentShader: 'void main() {\n#include <common>\n#include <color_fragment>\n#include <emissivemap_fragment>\n}' };
tall.material.onBeforeCompile(fake);
ok(fake.uniforms.uWorldGrassTime && fake.uniforms.uWorldGrassPlayer, 'shader uniforms wired');
ok(fake.vertexShader.includes('uniform float uWorldGrassTime;'), 'wind time uniform declared');
ok(fake.vertexShader.includes('uniform vec3 uWorldGrassPlayer;'), 'player uniform declared');
ok(fake.vertexShader.includes('instanceMatrix[3]'), 'wind phase uses instance world position');
ok(fake.vertexShader.includes('sin(uWorldGrassTime'), 'wind moves blades over time');
ok(fake.vertexShader.includes('smoothstep(0.15, 2.5'), 'player bend radius is 2.5 m');
ok(fake.vertexShader.includes('transformed.y -='), 'pushed blades dip their tips');
// Wildflower attribute + shader (tall material only).
{
  const fl = tall.geometry.getAttribute('aFlower');
  ok(!!fl && fl.isInstancedBufferAttribute, 'tall mesh carries a per-instance aFlower flag');
  ok(fl.count === GRASS_TIER_COUNTS.tall[2], 'aFlower covers the full tall cap');
  const fakeF = { uniforms: {}, vertexShader: 'void main() {\n#include <common>\n#include <begin_vertex>\n}', fragmentShader: 'void main() {\n#include <common>\n#include <color_fragment>\n#include <emissivemap_fragment>\n}' };
  tall.material.onBeforeCompile(fakeF);
  ok(fakeF.vertexShader.includes('aDot > 0.5 && aFlower < 0.5'), 'shader collapses blossoms on non-flower instances');
  ok(fakeF.vertexShader.includes('vDot = aDot'), 'shader passes the blossom flag to the fragment stage');
  ok(fakeF.fragmentShader.includes('vDot') && fakeF.fragmentShader.includes('vec3(0.96, 0.93, 0.84)'), 'blossoms shade cream-white');
  const fakeD = { uniforms: {}, vertexShader: 'void main() {\n#include <common>\n#include <begin_vertex>\n}', fragmentShader: 'void main() {\n#include <common>\n#include <color_fragment>\n#include <emissivemap_fragment>\n}' };
  dry.material.onBeforeCompile(fakeD);
  ok(!fakeD.vertexShader.includes('aFlower') && !fakeD.vertexShader.includes('aDot'), 'dry material keeps its own program (no blossom attributes)');
  ok(tall.material.customProgramCacheKey() !== dry.material.customProgramCacheKey(), 'tall and dry have separate cache keys');
  eq(GRASS_TIER_COUNTS.tall.join('/'), '360/600/900', 'tall cap stays 360/600/900 (flowers inside it)');
  eq(GRASS_TIER_COUNTS.dry.join('/'), '100/180/280', 'dry cap stays 100/180/280');
  const flN = wd.debug().grass.flowers;
  ok(flN > 0 && flN <= tall.count, `wildflowers counted inside the tall cap (${flN}/${tall.count})`);
  ok(tall.count <= GRASS_TIER_COUNTS.tall[2], 'tall instances stay inside the cap');
}

// Update ranges cover only the live instances (no whole-buffer waste).
ok(tall.instanceMatrix.updateRanges.length === 1
  && tall.instanceMatrix.updateRanges[0].count === tall.count * 16,
`tall upload range covers live instances (${JSON.stringify(tall.instanceMatrix.updateRanges)})`);

// Per-frame update: no allocation, clock advances, player maps y -> world -z.
const uT = fake.uniforms.uWorldGrassTime;
const uP = fake.uniforms.uWorldGrassPlayer;
const tBefore = uT.value;
wd.update({ x: 2352, y: -2518 }, 0.1);
ok(Math.abs((uT.value - tBefore) - 0.1) < 1e-4, 'wind clock advances');
ok(uP.value.x === 2352 && uP.value.y === 0 && uP.value.z === 2518, 'player world position mirrors map y');
const focusA = wd.debug().grass.focus;
wd.update({ x: 2352 + 12, y: -2518 }, 0.05);
ok(wd.debug().grass.focus.x === focusA.x, 'a 12 m move does not rebuild grass (48 m cells)');
wd.update({ x: 2352 + GRASS_REBUILD_M + 2, y: -2518 }, 0.05);
ok(wd.debug().grass.focus.x !== focusA.x, `grass rebuilds after ${GRASS_REBUILD_M} m`);

// Tier ladder: Q0 < Q1 < Q2 counts, radius grows with the tier.
const counts = {};
for (const q of [0, 1, 2]) {
  wd.setQuality(q);
  wd.update({ x: 2352, y: -2518 }, 0.016);
  const d = wd.debug().grass;
  counts[q] = { tall: d.tall, dry: d.dry, radius: d.radiusM };
  ok(d.tall <= GRASS_TIER_COUNTS.tall[q] && d.dry <= GRASS_TIER_COUNTS.dry[q],
    `Q${q} within caps (${d.tall}/${d.dry})`);
  ok(d.radiusM === GRASS_RADIUS_M[q], `Q${q} radius ${d.radiusM} m`);
}
ok(counts[0].tall > 0 && counts[0].tall <= counts[1].tall && counts[1].tall <= counts[2].tall,
  `tall clumps grow by tier (${counts[0].tall} -> ${counts[1].tall} -> ${counts[2].tall})`);
ok(counts[2].tall > counts[0].tall, 'Q2 shows more tall clumps than Q0');

// Travel far: cache evicts far tiles and never clears/rebuilds en masse.
for (const [px, py] of [[1065, -1091], [-1200, 900], [3600, -3000], [2352, -2518]]) {
  wd.update({ x: px, y: py }, 0.016);
  const d = wd.debug().grass;
  ok(d.tilesCached <= 360, `grass tile cache bounded after travel (${d.tilesCached})`);
}
ok(wd.debug().grass.tilesCachedMax <= 360,
  `grass tile cache peak within cap (${wd.debug().grass.tilesCachedMax})`);

// Quality 0 is the phone crop; no lights are created by grass.
let lights = 0;
scene.traverse(o => { if (o.isLight) lights += 1; });
eq(lights, 0, 'grass adds no lights');
wd.setQuality(0);
wd.update({ x: 26, y: -630 }, 0.016);
ok(tall.visible === true && tall.count > 0, 'grass stays visible at tier 0');

// Placed clumps are deterministic and respect the 48 m cell grid.
const model = wd.model;
const c1 = generateGrassCell(model, 4, 5, GRASS_CELL_M);
const c2 = generateGrassCell(model, 4, 5, GRASS_CELL_M);
eq(JSON.stringify(c1), JSON.stringify(c2), 'grass cells are deterministic');
ok(c1.every(c => c.kind === 'tall' || c.kind === 'dry'), 'only tall clumps and dry weeds');
ok(c1.length > 0 && c1.length <= 45, `cell clump count within density cap (${c1.length})`);
ok(typeof reseatFn === 'function' && Number.isFinite(wd.reseat()), 'reseat works');
wd.dispose();
ok(!scene.children.some(o => o.name === 'world-dressing'), 'dispose removes group');

console.log(`vfx_grass_test PASS (${checks} checks)`, JSON.stringify({ counts, rebuildM: GRASS_REBUILD_M }));
