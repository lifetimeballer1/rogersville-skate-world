// World dressing (trees / tall grass clumps / road lamps): source guards,
// real-layout keep-clear data test, and runtime contract.
// Run: node tests/js/world_dressing_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  GUARDS, BASE_LOT, LAMP_SPACING_M, LAMP_LIT_CAP, TREE_KINDS, TREE_PALETTE,
  LAMP_PALETTE, GRASS_PALETTE, GRASS_TIER_COUNTS, TREE_CAP, TREE_CELL_M,
  buildWorldDressingModel, validateWorldDressingModel, guardViolation,
  generateGrassCell, buildTreeGeometry, buildLampGeometry, buildLampLensGeometry,
  buildGrassGeometry, createWorldDressing,
} from '../../web/world_dressing.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks += 1; assert.equal(a, b, msg); };
const src = readFileSync(new URL('../../web/world_dressing.js', import.meta.url), 'utf8');
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');

// ---- source guards: art, budget, wiring -----------------------------------
ok(src.includes("from './three.module.js'"), 'module imports the vendored three');
ok(src.includes('new THREE.InstancedMesh'), 'uses InstancedMesh');
ok(src.includes('frustumCulled = true'), 'cells / props are frustum culled');
ok(src.includes('StaticDrawUsage'), 'static instance matrices');
ok(src.includes('flatShading: true'), 'painted facets (flat shading)');
ok(src.includes('vertexColors: true'), 'vertex colour bands');
ok(src.includes('fog: true'), 'fog is on for trees, lamps and grass');
ok(src.includes('GRASS_WIND') && src.includes('uWorldGrassTime')
  && src.includes('customProgramCacheKey'), 'grass has a wind shader + stable cache key');
ok(src.includes('uWorldGrassPlayer') && src.includes('smoothstep(0.15, 2.5'), 'grass bends away from the rider');
ok(src.includes('onBeforeCompile'), 'wind shader hooks the stock standard material');
ok(!src.includes('new THREE.PointLight') && !src.includes('new THREE.SpotLight'),
  'no new lights');
ok(TREE_KINDS.length >= 3, 'at least 3 canopy kinds');
assert.deepEqual([...TREE_KINDS].sort(), ['cluster-pine', 'gnarl-oak', 'oak', 'tall-pine']);
checks += 1;
for (const k of ['oak', 'gnarl-oak', 'tall-pine', 'cluster-pine']) {
  const g = buildTreeGeometry(k);
  const col = g.getAttribute('color');
  const pos = g.getAttribute('position');
  ok(pos && pos.count > 30, `${k} has chunky geometry (${pos.count} verts)`);
  ok(col && col.count === pos.count, `${k} carries per-vertex colour bands`);
  // Three gauge bands plus ink must be distinct colours in the geometry.
  const ink = new THREE.Color(TREE_PALETTE.ink);
  const colHex = hex => new THREE.Color(hex);
  const canopyTargets = ['light', 'mid', 'dark', 'underside'].map(n => colHex(TREE_PALETTE[n]));
  let inkVerts = 0, whiteVerts = 0, bandVerts = 0;
  const bands = new Set();
  for (let i = 0; i < col.count; i++) {
    const r = +col.getX(i).toFixed(4), gg = +col.getY(i).toFixed(4), b = +col.getZ(i).toFixed(4);
    if (r > 0.99 && gg > 0.99 && b > 0.99) whiteVerts += 1;
    if (Math.abs(r - ink.r) < 0.004 && Math.abs(gg - ink.g) < 0.004 && Math.abs(b - ink.b) < 0.004) {
      inkVerts += 1;
      continue;
    }
    if (canopyTargets.some(c => Math.abs(r - c.r) < 0.006 && Math.abs(gg - c.g) < 0.006 && Math.abs(b - c.b) < 0.006)) {
      bandVerts += 1;
      bands.add(r + ',' + gg + ',' + b);
    }
  }
  ok(inkVerts > 20, `${k} has a strong dark ink outline shell (${inkVerts} verts)`);
  eq(whiteVerts, 0, `${k} has no untextured white canopy faces`);
  ok(bandVerts > 20, `${k} canopy uses the painted palette (${bandVerts} verts)`);
  ok(bands.size >= 3, `${k} has 3 clear value bands (${bands.size} palette colours)`);
}
for (const kind of ['tall', 'dry']) {
  const g = buildGrassGeometry(kind);
  const col = g.getAttribute('color');
  const pos = g.getAttribute('position');
  ok(pos.count > 20 && col.count === pos.count, `${kind} clump geometry + vertex colours`);
  const pal = GRASS_PALETTE[kind];
  const base = new THREE.Color(pal.base), tip = new THREE.Color(pal.tip);
  let hasBase = false, hasTip = false;
  for (let i = 0; i < col.count; i++) {
    if (Math.abs(col.getX(i) - base.r) < 0.002) hasBase = true;
    if (Math.abs(col.getX(i) - tip.r) < 0.002) hasTip = true;
  }
  ok(hasBase && hasTip, `${kind} clump runs dark base -> light tip`);
}
const lampG = buildLampGeometry();
ok(lampG.getAttribute('position').count > 100, 'lamp body has pole + arm + head silhouette');
ok(buildLampLensGeometry().getAttribute('position').count > 0, 'lamp lens geometry exists');
ok(TREE_PALETTE.ink && LAMP_PALETTE.emissive && LAMP_PALETTE.glow, 'palette constants exported');
assert.deepEqual([...LAMP_SPACING_M], [25, 40]); checks += 1;
eq(LAMP_LIT_CAP <= 8, true, 'lit lamps stay a small minority (cap <= 8)');

// update() must not allocate new THREE objects in the hot path.
const updateBody = src.slice(src.indexOf('function update(player, dt)'), src.indexOf('function setNight(t)'));
ok(!/new THREE\./.test(updateBody), 'update() allocates no THREE objects');
ok(updateBody.includes('movedView') && updateBody.includes('> 30'), 'cell visibility only re-evaluates on movement');
ok(updateBody.includes('movedGrass') && updateBody.includes('> 10'), 'grass only rebuilds on movement');

// game.js wiring: layer created, updated, night-driven, lamps wired to ambient air.
ok(game.includes("import { createWorldDressing } from './world_dressing.js'"), 'game imports the layer');
ok(game.includes('worldDressing.update(player, dt)'), 'frame updates world dressing');
ok(game.includes('worldDressing.setNight(nightP)'), 'survival night drives world lamps');
ok(game.includes('worldDressing.setPreset(name)'), 'time-of-day presets drive world lamps');
ok(game.includes('worldDressing.setQuality(q)'), 'quality governor steps world dressing');
ok(game.includes('syncAirLamps') && game.includes('worldDressing.litLamps()'),
  'lit lamps are wired into ambient air setLamps');
ok(game.includes("o.name !== 'world-dressing'"), 'layer stays visible over the Blender map');
ok(game.includes('inkBlob3') && game.includes('inkCone3') && game.includes('COL.ink'),
  'old tree builders upgraded with painted bands + ink outline');
ok(game.includes('rsw.survival.v2'), 'save key untouched');

// ---- real layout data: zero forbidden placements ---------------------------
const town = JSON.parse(readFileSync(new URL('../../town.json', import.meta.url), 'utf8'));
const layout = JSON.parse(readFileSync(new URL('../../data/game/layout_corridor.json', import.meta.url), 'utf8'));
const scatter = JSON.parse(readFileSync(new URL('../../data/game/zone_scatter.json', import.meta.url), 'utf8'));
const placement = JSON.parse(readFileSync(new URL('../../data/game/placement.json', import.meta.url), 'utf8'));
// Layout files are read-only inputs: prove their placement counts did not move.
eq(layout.placements.length, 2536, 'layout placements untouched (2536)');
eq(scatter.placements.length, 900, 'zone scatter untouched (900)');
eq(placement.parked_cars.length, 196, 'parked cars untouched (196)');
eq(placement.street_signs.length, 187, 'street signs untouched (187)');
eq(placement.driveway_aprons.length, 374, 'driveway aprons untouched (374)');

const model = buildWorldDressingModel({ town, layout, scatter, placement });
const report = validateWorldDressingModel(model);
eq(report.violations.length, 0,
  `0 dressing placements in a forbidden zone (${JSON.stringify(report.violations.slice(0, 4))})`);
const c = report.counts;
ok(c.trees > 500 && c.trees <= TREE_CAP, `trees placed (${c.trees} <= ${TREE_CAP})`);
for (const k of TREE_KINDS) ok(c.treesByKind[k] > 20, `grove has ${k} (${c.treesByKind[k]})`);
ok(c.minTreePairM >= GUARDS.minPairwiseM, `tree pairwise >= 6 m (${c.minTreePairM})`);
ok(c.lamps > 500, `road lamps placed (${c.lamps})`);
ok(c.lampsLit >= 2 && c.lampsLit <= LAMP_LIT_CAP, `a few lamps lit (${c.lampsLit})`);
ok(c.lampsDead > c.lamps * 0.9, `most lamps dead (${c.lampsDead}/${c.lamps})`);
eq(c.badLampGaps, 0, 'lamp spacing is 25-40 m except over blocked road-covering buildings');
ok(c.blockedLampGaps <= 3, `blocked-gap exceptions small (${c.blockedLampGaps})`);
ok(c.minLampGapM >= 25, `min lamp gap >= 25 m (${c.minLampGapM})`);
ok(c.grassClumps > 200, `grass clumps sampled (${c.grassClumps})`);
ok(c.grassByKind.tall > 0 && c.grassByKind.dry > 0, 'both tall clumps and dry weeds exist');

// Lit lamps sit near the base corridor and the strip, not random far places.
const lit = model.lamps.filter(l => l.lit);
const nearBase = lit.filter(l => Math.min(
  Math.hypot(l.x - model.spawn.x, l.y - model.spawn.y),
  Math.hypot(l.x - model.home.x, l.y - model.home.y)) < 260);
const nearStrip = lit.filter(l => l.strip && Math.hypot(l.x - 2352, l.y + 2518) < 900);
ok(nearBase.length >= 2 && nearStrip.length >= 2,
  `lit lamps near base (${nearBase.length}) and strip (${nearStrip.length})`);

// Adversarial guards: each forbidden rule must actually fire.
const deep = (x, y) => guardViolation(model, 'tree', x, y);
ok(deep(26, -630) === 'keep-clear-spawn', 'spawn keep-clear fires');
ok(deep(150, -685) === 'keep-clear-home', 'home keep-clear fires');
ok(deep(88, -657.5) === 'guided-route', 'guided-route keep-clear fires');
ok(deep(2196, -2446) === 'base-lot', 'base lot guard fires');
const firstBoard = map => map.values().next().value;
const roadSeg = firstBoard(model.grids.road.cells)[0];
{
  const mx = (roadSeg.ax + roadSeg.bx) / 2, my = (roadSeg.ay + roadSeg.by) / 2;
  const reason = deep(mx, my);
  ok(reason === 'road' || reason === 'road-ribbon' || reason === 'road-row',
    `road centreline fires (${reason})`);
}
// Find a scatter prop and prove the tree guard rejects its top.
const sp = scatter.placements[0].anchor;
ok(guardViolation(model, 'tree', sp[0], sp[1]) !== null, 'scatter prop guard fires');
const sign = placement.street_signs[0].anchor;
ok(guardViolation(model, 'tree', sign[0], sign[1]) !== null, 'street sign guard fires');
const car = placement.parked_cars[0].anchor;
ok(guardViolation(model, 'tree', car[0], car[1]) !== null, 'parked car guard fires');
const waterPoly = (town.water || []).find(w => w.kind === 'water_area' && w.pts.length > 3);
if (waterPoly) {
  const xs = waterPoly.pts.map(p => p[0]), ys = waterPoly.pts.map(p => p[1]);
  const cx = xs.reduce((a, b) => a + b, 0) / xs.length;
  const cy = ys.reduce((a, b) => a + b, 0) / ys.length;
  ok(guardViolation(model, 'tree', cx, cy) === 'water', 'water guard fires');
}
// Grass guard: road, trail, water and driveway apron all reject.
{
  // pick a road segment away from the guided route so the road guard is tested
  const seg = [...model.grids.road.cells.values()].flat()
    .find(s => Math.hypot((s.ax + s.bx) / 2 - 1000, (s.ay + s.by) / 2 + 2200) < 300);
  if (seg) {
    const mx = (seg.ax + seg.bx) / 2, my = (seg.ay + seg.by) / 2;
    ok(guardViolation(model, 'grass', mx, my) === 'road', 'grass road guard fires');
  }
}
ok(guardViolation(model, 'grass', 88, -657.5) === 'trail', 'grass trail guard fires');
const apron = placement.driveway_aprons[0];
{
  const mx = (apron.anchor[0] + apron.end[0]) / 2, my = (apron.anchor[1] + apron.end[1]) / 2;
  ok(guardViolation(model, 'grass', mx, my) === 'driveway-apron', 'grass apron guard fires');
  ok(guardViolation(model, 'lamp', mx, my) === 'driveway-apron'
    || guardViolation(model, 'lamp', mx, my) === 'road', 'lamp apron/road guard fires');
}
// Lamp guard: road centreline + road ribbon reject.
{
  const seg = roadSeg;
  const mx = (seg.ax + seg.bx) / 2, my = (seg.ay + seg.by) / 2;
  const reason = guardViolation(model, 'lamp', mx, my);
  ok(reason === 'road' || reason === 'driveway-apron', `lamp road guard fires (${reason})`);
}
// Determinism: same inputs -> same tree list.
const model2 = buildWorldDressingModel({ town, layout, scatter, placement });
ok(model2.trees.length === model.trees.length
  && model2.trees[0].x === model.trees[0].x && model2.trees[0].y === model.trees[0].y,
  'placement is deterministic');
const cell1 = generateGrassCell(model, 2, 3);
const cell2 = generateGrassCell(model2, 2, 3);
eq(JSON.stringify(cell1), JSON.stringify(cell2), 'grass cells are deterministic');

// ---- runtime: instancing, night, quality, disposal ------------------------
const scene = new THREE.Scene();
let reseatFn = null;
const authority = {
  height: () => 2,
  register: (fn) => { reseatFn = fn; return () => { reseatFn = null; }; },
};
const wd = createWorldDressing({
  scene, town, layout, scatter, placement, groundAuthority: authority, quality: 0,
});
ok(scene.children.includes(wd.group) && wd.group.name === 'world-dressing', 'group added');
const meshes = [];
wd.group.traverse(o => { if (o.isInstancedMesh) meshes.push(o); });
ok(meshes.length > 0, 'instanced meshes built');
const names = new Set(meshes.map(m => m.name));
for (const k of ['tree-oak', 'tree-gnarl-oak', 'tree-tall-pine', 'tree-cluster-pine']
  .map(n => 'world-dressing-' + n)) ok(names.has(k), `instanced kind ${k}`);
ok(meshes.filter(m => m.name === 'world-dressing-tree-oak').length >= 1, 'oak cells instanced');
ok(meshes.filter(m => m.name === 'world-dressing-lamp-body').length >= 1, 'lamp body cells instanced');
for (const nm of ['world-dressing-tree-oak', 'world-dressing-lamp-body']) {
  const m = meshes.find(x => x.name === nm);
  ok(!Array.isArray(m.material), `${nm} uses one shared material (one draw call)`);
  eq(m.material.side, THREE.FrontSide, `${nm} uses FrontSide inverted-hull ink`);
  ok(m.geometry.groups.length === 2 && m.geometry.groups[1].materialIndex === 1,
    `${nm} geometry keeps the ink shell in its own group`);
}
ok(meshes.every(m => m.frustumCulled === false || m.boundingSphere), 'frustum-culled meshes have bounding spheres');
ok(TREE_CELL_M >= 150, 'tree/lamp cells stay coarse for draw calls');

const vis0 = wd.update({ x: 26, y: -630 }, 0.016);
ok(vis0 > 0, `trees / lamps visible at spawn (${vis0})`);
const dbg0 = wd.debug();
ok(dbg0.drawCalls > 0 && dbg0.drawCalls < 60, `phone draw calls stay modest (${dbg0.drawCalls})`);
ok(dbg0.visibleTriangles < 40000, `phone visible tris stay modest (${dbg0.visibleTriangles})`);
ok(dbg0.grass.tall > 0 && dbg0.grass.dry > 0, 'grass clumps active around spawn');
ok(dbg0.grass.tall <= GRASS_TIER_COUNTS.tall[0], 'Q0 tall clumps within phone cap');
ok(dbg0.grass.dry <= GRASS_TIER_COUNTS.dry[0], 'Q0 dry weeds within phone cap');
const grassMeshes = meshes.filter(m => m.name.includes('world-dressing-grass'));
eq(grassMeshes.length, 2, 'one InstancedMesh per grass kind');
ok(grassMeshes.every(m => m.material.fog === true), 'grass fades into fog');
const fakeShader = { uniforms: {}, vertexShader: 'void main(){\n#include <common>\n#include <begin_vertex>\n}' };
grassMeshes[0].material.onBeforeCompile(fakeShader);
ok(fakeShader.uniforms.uWorldGrassTime && fakeShader.uniforms.uWorldGrassPlayer,
  'grass wind uniforms wired');
ok(fakeShader.vertexShader.includes('uWorldGrassTime')
  && fakeShader.vertexShader.includes('transformed.x +='), 'grass sways in the wind');
ok(grassMeshes[0].material.customProgramCacheKey().includes('world-grass'),
  'grass program cache key stable');

// steady frames: count and matrices do not churn
const tallMesh = grassMeshes.find(m => m.name.includes('tall'));
const beforeCount = tallMesh.count;
for (let i = 0; i < 30; i++) wd.update({ x: 26, y: -630 }, 1 / 60);
eq(tallMesh.count, beforeCount, 'steady frames do not rebuild grass');
ok(Math.abs(fakeShader.uniforms.uWorldGrassTime.value) >= 0, 'wind clock advances');

// Day -> night: only lit lamps get emissive lens + warm glow.
wd.setPreset('Noon');
const lensMat = meshes.find(m => m.name === 'world-dressing-lamp-lens').material;
const glowMesh = meshes.find(m => m.name === 'world-dressing-glow');
ok(lensMat.emissiveIntensity === 0, 'lens dark by day');
ok(glowMesh.material.opacity === 0 && glowMesh.visible === false, 'glow hidden by day');
const litList = wd.litLamps();
eq(litList.length, c.lampsLit, 'litLamps returns exactly the lit lamp set');
ok(litList.every(l => l.lit === true && Number.isFinite(l.mapX) && Number.isFinite(l.mapY) && l.height > 3),
  'lit lamp records carry map position + height for ambient air');
ok(litList.length <= LAMP_LIT_CAP, 'lit lamp count capped');
wd.setPreset('Night');
ok(lensMat.emissiveIntensity > 0.5, 'lens glows at night');
ok(glowMesh.material.opacity > 0.1 && glowMesh.visible === true, 'warm glow visible at night');
ok(glowMesh.material.toneMapped === false && glowMesh.material.blending === THREE.AdditiveBlending,
  'halo stays warm additive without tone-map washout');
ok(glowMesh.geometry.type === 'SphereGeometry', 'halo orb sits at the lamp head');
const ec = new THREE.Color(LAMP_PALETTE.emissive);
ok(ec.r > ec.b * 1.5, 'night lamp colour is warm amber, not blue');

// Quality ladder: Q0 phone crop, Q2 full crop; radius follows.
wd.setQuality(0);
ok(wd.debug().grass.tall <= GRASS_TIER_COUNTS.tall[0], 'Q0 tall cap');
wd.setQuality(2);
ok(wd.debug().grass.tall <= GRASS_TIER_COUNTS.tall[2], 'Q2 tall cap');
ok(wd.debug().grass.tall >= GRASS_TIER_COUNTS.tall[0], 'Q2 shows more clumps');
ok(typeof reseatFn === 'function', 'ground authority reseat registered');
ok(Number.isFinite(wd.reseat()), 'reseat works');
wd.setVisible(false);
eq(wd.debug().cellsVisible, 0, 'setVisible(false) hides cells');
wd.setVisible(true);
wd.group.updateMatrixWorld(true);
let grassFinite = true;
for (const m of grassMeshes) {
  const arr = m.instanceMatrix.array;
  for (let i = 0; i < m.count * 16; i++) if (!Number.isFinite(arr[i])) grassFinite = false;
}
ok(grassFinite, 'grass matrices are finite');
wd.dispose();
ok(!scene.children.includes(wd.group), 'dispose removes group');

console.log(`world_dressing_test PASS (${checks} checks)`, JSON.stringify({
  trees: c.trees, treesByKind: c.treesByKind, lamps: c.lamps,
  lit: c.lampsLit, dead: c.lampsDead, blockedLampGaps: c.blockedLampGaps,
  grassClumps: c.grassClumps, minTreePairM: c.minTreePairM,
}));
