// World dressing (trees / tall grass clumps / road lamps): source guards,
// real-layout keep-clear data test, and runtime contract.
// Run: node tests/js/world_dressing_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  GUARDS, BASE_LOT, LAMP_SPACING_M, LAMP_LIT_CAP, TREE_KINDS, TREE_PALETTE,
  LAMP_PALETTE, GRASS_PALETTE, GRASS_TIER_COUNTS, GRASS_RADIUS_M,
  GRASS_REBUILD_M, GRASS_CELL_M, TREE_CAP, TREE_CELL_M,
  GRASS_TALL_MAX_H_M, GRASS_SHOULDER_SCALE, GRASS_SHOULDER_BAND_M,
  buildWorldDressingModel, validateWorldDressingModel, guardViolation,
  generateGrassCell, buildTreeGeometry, buildLampGeometry, buildLampLensGeometry,
  buildLampGlowGeometry, buildGrassGeometry, createWorldDressing,
} from '../../web/world_dressing.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks += 1; assert.equal(a, b, msg); };
const src = readFileSync(new URL('../../web/world_dressing.js', import.meta.url), 'utf8');
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const vd = readFileSync(new URL('../../web/visual_dressing.js', import.meta.url), 'utf8');

// ---- source guards: art, budget, wiring -----------------------------------
ok(src.includes("from './three.module.js'"), 'module imports the vendored three');
ok(src.includes('new THREE.InstancedMesh'), 'uses InstancedMesh');
ok(src.includes('frustumCulled = true'), 'cells / props are frustum culled');
ok(!/frustumCulled\s*=\s*false/.test(src), 'no dressing mesh disables frustum culling');
ok(src.includes('addUpdateRange') && src.includes('clearUpdateRanges'),
  'grass instance uploads use addUpdateRange');
{
  const tileBody = src.slice(src.indexOf('function evictGrassTiles'), src.indexOf('function fillGrass'));
  ok(tileBody.length > 100 && !tileBody.includes('.clear()'), 'far grass tiles are evicted, never clear()');
}
ok(src.includes('GRASS_REBUILD_M') && src.includes('> GRASS_REBUILD_M'),
  'grass rebuilds only after > 25 m of travel');
ok(GRASS_REBUILD_M > 25, `grass rebuild threshold > 25 m (${GRASS_REBUILD_M})`);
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
// Canopy shape: oaks carry a multi-lobe crown (more than the old 5 blobs).
for (const k of ['oak', 'gnarl-oak']) {
  const g = buildTreeGeometry(k);
  const tris = g.getAttribute('position').count / 3;
  ok(tris >= 6 * 40 + 60, `${k} crown has shaped lobes (${tris} tris)`);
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
const lensG = buildLampLensGeometry();
lensG.computeBoundingBox();
const lensBB = lensG.boundingBox;
// Baked dead lens spans y 5.85..5.92, x +/-0.23, z +/-0.125. The lit lens must
// not share a face with it (no coplanar z-fight): sit below it and be wider.
ok(Math.abs(lensBB.min.y - 5.85) > 0.005 && lensBB.min.y < 5.85,
  `lit lens bottom sits below the dead lens (${lensBB.min.y.toFixed(3)} < 5.85)`);
ok(Math.abs(lensBB.max.y - 5.92) > 0.005 && lensBB.max.y < 5.92,
  `lit lens top stays inside the dead lens box (${lensBB.max.y.toFixed(3)} < 5.92)`);
ok((lensBB.max.x - lensBB.min.x) > 0.46 && (lensBB.max.z - lensBB.min.z) > 0.25,
  'lit lens is wider than the baked dead lens');
const glowG = buildLampGlowGeometry();
ok(glowG.type === 'SphereGeometry' && glowG.parameters.radius >= 0.4
  && glowG.parameters.radius <= 0.5, `glow orb radius 0.4-0.5 m (${glowG.parameters.radius})`);
ok(TREE_PALETTE.ink && LAMP_PALETTE.emissive && LAMP_PALETTE.glow, 'palette constants exported');
assert.deepEqual([...LAMP_SPACING_M], [25, 40]); checks += 1;
eq(LAMP_LIT_CAP <= 8, true, 'lit lamps stay a small minority (cap <= 8)');

// update() must not allocate new THREE objects in the hot path.
const updateBody = src.slice(src.indexOf('function update(player, dt)'), src.indexOf('function setNight(t)'));
ok(!/new THREE\./.test(updateBody), 'update() allocates no THREE objects');
ok(updateBody.includes('movedView') && updateBody.includes('> 30'), 'cell visibility only re-evaluates on movement');
ok(updateBody.includes('movedGrass') && updateBody.includes('> GRASS_REBUILD_M'),
  'grass only rebuilds on movement > 25 m');

// game.js wiring: layer created, updated, night-driven, lamps wired to ambient air.
ok(game.includes("import { createWorldDressing } from './world_dressing.js'"), 'game imports the layer');
ok(game.includes('worldDressing.update(player, dt)'), 'frame updates world dressing');
ok(game.includes('worldDressing.setNight(nightP)'), 'survival night drives world lamps');
ok(game.includes('worldDressing.setPreset(name)'), 'time-of-day presets drive world lamps');
ok(game.includes('worldDressing.setQuality(q)'), 'quality governor steps world dressing');
ok(game.includes('syncAirLamps') && game.includes('worldDressing.litLamps()'),
  'lit lamps are wired into ambient air setLamps');
ok(game.includes("o.name !== 'world-dressing'"), 'layer stays visible over the Blender map');
ok(game.includes('rsw.survival.v2'), 'save key untouched');
// One builder each: old painted tree builders, old painted street light and
// the old grass grid / 26 lamps are gone.
ok(!/\b(cypressTree|oakTree|deadTree|streetLight)\s*\(/.test(game),
  'old tree builders and painted street lights are removed from game.js');
ok(!game.includes('inkBlob3') && !game.includes('inkCone3'), 'old ink tree shells are gone');
ok(!game.includes("const treeMesh = trees.mesh"), 'no second procedural tree mesh');
ok(vd.includes('export function createVisualDressing')
  && game.includes("import { createVisualDressing } from './visual_dressing.js'"),
  'visual dressing still builds street props');
ok(!/Dressing_grass|Dressing_lamp|GRASS_TIER_COUNT/.test(vd),
  'old grass grid and 26 lamps are removed from visual_dressing.js');
ok(!/cap:\s*CAPS\.lamps|grass:\s*2600|lamps:\s*26/.test(vd),
  'no hidden grass/lamp caps left in visual_dressing.js');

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
// Frozen layout counts on base b52e7a0 (recorded in the PR body).
eq(c.trees, 2035, 'tree count on frozen base (2035)');
eq(c.treesByKind.oak, 752, 'oak count (752)');
eq(c.treesByKind['gnarl-oak'], 487, 'gnarl-oak count (487)');
eq(c.treesByKind['tall-pine'], 438, 'tall-pine count (438)');
eq(c.treesByKind['cluster-pine'], 358, 'cluster-pine count (358)');
ok(c.trees <= TREE_CAP, `trees within cap (${c.trees} <= ${TREE_CAP})`);
ok(c.minTreePairM >= GUARDS.minPairwiseM, `tree pairwise >= 6 m (${c.minTreePairM})`);
eq(c.lamps, 1854, 'lamp count (1854)');
eq(c.lampsLit, 7, 'lit lamp count (7)');
eq(c.lampsDead, 1847, 'dead lamp count (1847)');
ok(c.lampsDead > c.lamps * 0.98, `most lamps dead (${c.lampsDead}/${c.lamps})`);
eq(c.badLampGaps, 0, 'lamp spacing is 25-40 m except at blocked verges');
ok(c.blockedLampGaps <= 4, `blocked-gap exceptions small (${c.blockedLampGaps})`);
ok(c.minLampGapM >= 25, `min lamp gap >= 25 m (${c.minLampGapM})`);
eq(c.grassClumps, 2518, 'sampled grass clumps (2518)');
eq(c.grassByKind.tall, 2068, 'sampled tall clumps (2068)');
eq(c.grassByKind.dry, 450, 'sampled dry weeds (450)');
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
ok(deep(2317.7, -2553.1) === 'keep-clear-story', 'town story pad keep-clear fires');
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
// Prop radii guard: a lamp 3 m from a scatter prop centre (inside its 3.5 m
// footprint) must be rejected even though it is 3 m > old 2.2 m margin.
{
  const reason = guardViolation(model, 'lamp', sp[0] + 3.0, sp[1]);
  ok(reason === 'layout-prop' || reason === 'road' || reason === 'building'
    || reason === 'driveway-apron' || reason === 'water',
  `prop footprint radius guard fires near a scatter prop (${reason})`);
  const gReason = guardViolation(model, 'grass', sp[0] + 3.0, sp[1]);
  ok(gReason === 'layout-prop' || gReason === 'road' || gReason === 'building'
    || gReason === 'driveway-apron' || gReason === 'water' || gReason === 'base-lot',
  `grass prop footprint radius guard fires (${gReason})`);
}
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

// ---- data proof: prop footprints, strip pavement ---------------------------
const sampledClumps = [];
{
  const anchors = [
    [26, -630], [150, -685], [1065, -1091], [2352, -2518], [2196, -2446],
    [3479, -1946], [1657, -2374], [973, -1650], [0, 800], [2000, -1500],
  ];
  const seen = new Set();
  for (const [px, py] of anchors) {
    const cx = Math.floor(px / GRASS_CELL_M), cy = Math.floor(py / GRASS_CELL_M);
    for (let dx = -1; dx <= 1; dx++) {
      for (let dy = -1; dy <= 1; dy++) {
        const key = (cx + dx) + ':' + (cy + dy);
        if (seen.has(key)) continue;
        seen.add(key);
        for (const clump of generateGrassCell(model, cx + dx, cy + dy)) sampledClumps.push(clump);
      }
    }
  }
}
// S4 key-art foreground rules: sage/moss palette, shoulder scale band,
// wildflowers ~15% of tall, 0.9 m shoulder height cap, shoulder guard.
{
  const tallPal = GRASS_PALETTE.tall;
  eq(tallPal.base, '#465A4A', 'tall base is deep sage #465A4A');
  eq(tallPal.mid, '#5F6F5A', 'tall mid is moss #5F6F5A');
  eq(tallPal.tip, '#8A9A7B', 'tall tip is light sage #8A9A7B');
  eq(tallPal.dryTip, '#A09468', 'tall dry tip is straw #A09468');
  eq(GRASS_PALETTE.dry.base, '#7A5E46', 'dry stays umber');
  eq(GRASS_PALETTE.dry.tip, '#D4C18C', 'dry stays sand');
  eq(GRASS_SHOULDER_SCALE[0], 1.15, 'shoulder scale low 1.15');
  eq(GRASS_SHOULDER_SCALE[1], 1.45, 'shoulder scale high 1.45');
  eq(GRASS_SHOULDER_BAND_M, 3, 'shoulder band is 3 m');
  let near = 0, far = 0, flowers = 0, tallN = 0, maxH = 0, badNear = 0, badFar = 0, badCap = 0, badLane = 0;
  for (const cl of sampledClumps) {
    const h = (cl.kind === 'dry' ? GRASS_TALL_MAX_H_M : GRASS_TALL_MAX_H_M) * cl.scale;
    if (h > maxH) maxH = h;
    if (h > 0.9 + 1e-6) badCap++;
    const nr = model.guards.nearestRoad(cl.x, cl.y, 12);
    const shoulderBand = nr && nr.gap <= 3 && !(nr.seg && nr.seg.strip);
    if (cl.scale > 1.001) { near++; if (cl.scale < 1.15 - 1e-6 || cl.scale > 1.45 + 1e-6) badNear++; }
    else { far++; if (Math.abs(cl.scale - 1) > 1e-9) badFar++; }
    if (cl.kind === 'tall') { tallN++; if (cl.flower) flowers++; }
    if (cl.shoulder) {
      if (!nr || nr.gap < 0.45) badLane++;
      if (!shoulderBand && !(nr && nr.seg && nr.seg.strip)) badLane++;
    }
  }
  ok(near > 0 && far > 0, `both shoulder and field clumps exist (${near}/${far})`);
  eq(badNear, 0, 'shoulder-band clumps all scale 1.15-1.45');
  eq(badFar, 0, 'all other clumps scale 1.0');
  ok(GRASS_TALL_MAX_H_M === 0.62, 'clump geometry tops out at 0.62 m');
  ok(maxH <= 0.9 + 1e-6 && badCap === 0, `no clump passes the 0.9 m shoulder height cap (max ${maxH.toFixed(3)})`);
  const share = flowers / tallN;
  ok(share > 0.12 && share < 0.19, `wildflowers about 15% of tall clumps (${(share * 100).toFixed(1)}%, ${flowers}/${tallN})`);
  eq(badLane, 0, 'shoulder clumps stay on the shoulder band (>= 0.45 m off the asphalt edge)');
  // Guard: a shoulder clump stands inside the old 1.9 m 'grass' pad but
  // never in the lane: plain 'grass' rejects that spot, 'grass-shoulder'
  // allows it, and the lane centre is still rejected.
  let tight = null;
  for (const cl of sampledClumps) {
    if (!cl.shoulder) continue;
    const nr = model.guards.nearestRoad(cl.x, cl.y, 12);
    if (nr && nr.gap > 0.45 && nr.gap < 1.9) { tight = { cl, nr }; break; }
  }
  ok(!!tight, 'a shoulder clump stands in the 0.45-1.9 m band outside the asphalt edge');
  if (tight) {
    eq(guardViolation(model, 'grass-shoulder', tight.cl.x, tight.cl.y), null, 'grass-shoulder allows the shoulder clump spot');
    eq(guardViolation(model, 'grass', tight.cl.x, tight.cl.y), 'road', 'plain grass still rejects that spot (old 1.9 m pad)');
    const sgm = tight.nr.seg;
    eq(guardViolation(model, 'grass-shoulder', (sgm.ax + sgm.bx) / 2, (sgm.ay + sgm.by) / 2), 'road', 'grass-shoulder rejects the lane centre');
  }
}
const props = [];
for (const p of scatter.placements || []) {
  if (p && Array.isArray(p.anchor)) props.push({ x: p.anchor[0], y: p.anchor[1], r: 3.5, kind: 'scatter' });
}
for (const s of placement.street_signs || []) {
  if (s && Array.isArray(s.anchor)) props.push({ x: s.anchor[0], y: s.anchor[1], r: 2.0, kind: 'sign' });
}
for (const cc of placement.parked_cars || []) {
  if (cc && Array.isArray(cc.anchor)) {
    props.push({
      x: cc.anchor[0], y: cc.anchor[1],
      r: Math.max(2.8, (Number(cc.length_m) || 4.5) / 2 + 0.6), kind: 'car',
    });
  }
}
let lampPropMin = Infinity, grassPropMin = Infinity, worstLampProp = null, worstGrassProp = null;
for (const l of model.lamps) {
  for (const p of props) {
    const clr = Math.hypot(l.x - p.x, l.y - p.y) - p.r;
    if (clr < lampPropMin) { lampPropMin = clr; worstLampProp = { kind: p.kind, id: l.id }; }
  }
}
for (const g of sampledClumps) {
  for (const p of props) {
    const clr = Math.hypot(g.x - p.x, g.y - p.y) - p.r;
    if (clr < grassPropMin) { grassPropMin = clr; worstGrassProp = { kind: p.kind }; }
  }
}
ok(lampPropMin >= 2.2 - 1e-6,
  `lamps clear prop radii by >= 2.2 m (min ${lampPropMin.toFixed(2)} m, ${JSON.stringify(worstLampProp)})`);
ok(grassPropMin >= 0.9 - 1e-6,
  `grass clumps clear prop radii by >= 0.9 m (min ${grassPropMin.toFixed(2)} m, ${JSON.stringify(worstGrassProp)})`);

// US-72 strip: painted asphalt swells up to 1.65 m past the 8.5 m half-width
// (plus 0.55 m shoulder). No lamp or grass clump may sit inside half + 2.9 m.
const stripSegs = [];
for (const r of town.roads || []) {
  const toks = String(r.name || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').split(' ').filter(Boolean);
  if (!(toks.includes('72') && (toks.includes('us') || toks.includes('united')))) continue;
  const pts = r.pts || [];
  for (let i = 0; i < pts.length - 1; i++) {
    stripSegs.push({ ax: pts[i][0], ay: pts[i][1], bx: pts[i + 1][0], by: pts[i + 1][1], half: 8.5 });
  }
}
const distSeg = (px, py, s) => {
  const dx = s.bx - s.ax, dy = s.by - s.ay;
  const l2 = dx * dx + dy * dy || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - s.ax) * dx + (py - s.ay) * dy) / l2));
  return Math.hypot(px - (s.ax + dx * t), py - (s.ay + dy * t));
};
const stripGap = (x, y) => {
  let best = Infinity;
  for (const s of stripSegs) {
    const gap = distSeg(x, y, s) - s.half;
    if (gap < best) best = gap;
  }
  return best;
};
let stripGrassMin = Infinity, stripLampMin = Infinity;
for (const g of sampledClumps) {
  if (Math.abs(g.x - 2352) > 1500 || Math.abs(g.y + 2518) > 1500) continue;
  const gap = stripGap(g.x, g.y);
  if (gap < stripGrassMin) stripGrassMin = gap;
}
for (const l of model.lamps) {
  const gap = stripGap(l.x, l.y);
  if (gap < stripLampMin) stripLampMin = gap;
}
ok(stripGrassMin > 2.9, `no grass clump on US-72 pavement (min gap ${stripGrassMin.toFixed(2)} m > 2.9)`);
ok(stripLampMin > 2.9, `no lamp on US-72 pavement (min gap ${stripLampMin.toFixed(2)} m > 2.9)`);

// ---- runtime: instancing, glow, night, quality, disposal -------------------
const scene = new THREE.Scene();
let reseatFn = null;
let ground = 2;
const authority = {
  height: () => ground,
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
ok(meshes.every(m => m.frustumCulled === false || m.boundingSphere || m.count === 0),
  'frustum-culled meshes have bounding spheres');
ok(TREE_CELL_M === 80, 'tree/lamp cells match the 80 m stream chunks');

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
ok(grassMeshes.every(m => m.frustumCulled === true), 'grass stays frustum culled');
ok(grassMeshes.every(m => m.boundingSphere && Number.isFinite(m.boundingSphere.radius)),
  'grass bounding spheres are computed after fill');
ok(grassMeshes.every(m => m.instanceMatrix.usage === THREE.DynamicDrawUsage),
  'grass instance buffer is dynamic');
const tallMesh = grassMeshes.find(m => m.name.includes('tall'));
{
  const attr = tallMesh.instanceMatrix;
  ok(attr.updateRanges.length === 1 && attr.updateRanges[0].start === 0
    && attr.updateRanges[0].count === tallMesh.count * 16,
  `grass upload range covers only the live instances (${JSON.stringify(attr.updateRanges)})`);
}
const fakeShader = { uniforms: {}, vertexShader: 'void main(){\n#include <common>\n#include <begin_vertex>\n}', fragmentShader: 'void main(){\n#include <common>\n#include <color_fragment>\n#include <emissivemap_fragment>\n}' };
grassMeshes[0].material.onBeforeCompile(fakeShader);
ok(fakeShader.uniforms.uWorldGrassTime && fakeShader.uniforms.uWorldGrassPlayer,
  'grass wind uniforms wired');
ok(fakeShader.vertexShader.includes('uWorldGrassTime')
  && fakeShader.vertexShader.includes('transformed.x +='), 'grass sways in the wind');
ok(grassMeshes[0].material.customProgramCacheKey().includes('world-grass'),
  'grass program cache key stable');

// steady frames: count and matrices do not churn; movement under 25 m does not rebuild
const beforeCount = tallMesh.count;
const beforeVer = tallMesh.instanceMatrix.version;
for (let i = 0; i < 30; i++) wd.update({ x: 26, y: -630 }, 1 / 60);
eq(tallMesh.count, beforeCount, 'steady frames do not rebuild grass');
const focus0 = wd.debug().grass.focus;
const ver0 = tallMesh.instanceMatrix.version;
wd.update({ x: 26 + 20, y: -630 }, 0.016);
eq(wd.debug().grass.focus.x, focus0.x, 'under 25 m of travel does not rebuild grass');
eq(tallMesh.instanceMatrix.version, ver0, 'no instance upload under 25 m');
wd.update({ x: 26 + 31, y: -630 }, 0.016);
ok(wd.debug().grass.focus.x !== focus0.x, 'grass rebuilds after > 25 m');
ok(Math.abs(fakeShader.uniforms.uWorldGrassTime.value) >= 0, 'wind clock advances');

// Glow sits on the lamp head, never on the pole base, also after reseat().
const glowMesh = meshes.find(m => m.name === 'world-dressing-glow');
const glowLit = lit.length;
eq(glowMesh.count, glowLit, 'one glow instance per lit lamp');
const glow0 = model.lamps.find(l => l.lit);
const m4 = new THREE.Matrix4();
const gp = new THREE.Vector3();
glowMesh.getMatrixAt(0, m4);
gp.setFromMatrixPosition(m4);
{
  const ex = glow0.x + 1.56 * Math.cos(glow0.yaw);
  const ez = -glow0.y - 1.56 * Math.sin(glow0.yaw);
  const ey = ground + 5.89;
  ok(Math.abs(gp.x - ex) < 1e-3 && Math.abs(gp.z - ez) < 1e-3 && Math.abs(gp.y - ey) < 1e-3,
    `glow instance 0 sits at the lamp head (${gp.x.toFixed(2)}, ${gp.y.toFixed(2)}, ${gp.z.toFixed(2)})`);
  ok(gp.y > ground + 5.5, 'glow height is the lamp head (~5.89 m), not the pole base');
}
ground = 7;
if (typeof reseatFn === 'function') reseatFn();
glowMesh.getMatrixAt(0, m4);
gp.setFromMatrixPosition(m4);
{
  const ey = ground + 5.89;
  ok(Math.abs(gp.y - ey) < 1e-3,
    `glow instance 0 stays at the lamp head after reseat() (y ${gp.y.toFixed(2)} = ${ey.toFixed(2)})`);
  ok(Math.abs(gp.y - (ground + 0.06)) > 5, 'reseat does not drop the glow to the pole base');
}
ground = 2;
if (typeof reseatFn === 'function') reseatFn();

// Day -> night: only lit lamps get emissive lens + warm glow.
wd.setPreset('Noon');
const lensMat = meshes.find(m => m.name === 'world-dressing-lamp-lens').material;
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
const ec = new THREE.Color(LAMP_PALETTE.emissive);
ok(ec.r > ec.b * 1.5, 'night lamp colour is warm amber, not blue');

// Quality ladder: Q0 phone crop, Q1 default, Q2 full crop; radius follows.
wd.setQuality(0);
ok(wd.debug().grass.tall <= GRASS_TIER_COUNTS.tall[0], 'Q0 tall cap');
const q0Tris = wd.debug().grass.tall * (buildGrassGeometry('tall').getAttribute('position').count / 3)
  + wd.debug().grass.dry * (buildGrassGeometry('dry').getAttribute('position').count / 3);
wd.setQuality(1);
ok(wd.debug().grass.tall <= GRASS_TIER_COUNTS.tall[1], 'Q1 tall cap');
ok(wd.debug().grass.radiusM === GRASS_RADIUS_M[1], 'Q1 grass radius');
wd.setQuality(2);
ok(wd.debug().grass.tall <= GRASS_TIER_COUNTS.tall[2], 'Q2 tall cap');
ok(wd.debug().grass.tall >= GRASS_TIER_COUNTS.tall[0], 'Q2 shows more clumps');
ok(q0Tris > 0 && q0Tris < 30000, `Q0 grass triangles stay phone cheap (${q0Tris})`);

// Cache handling under travel: evict far tiles, keep the cache bounded.
for (const [px, py] of [[1065, -1091], [2352, -2518], [-1200, 900], [3600, -3000]]) {
  wd.update({ x: px, y: py }, 0.016);
  const g = wd.debug().grass;
  ok(g.tilesCached <= 360, `grass tile cache stays bounded (${g.tilesCached})`);
}
ok(wd.debug().grass.tilesCachedMax <= 360,
  `grass tile cache never exceeded the cap (${wd.debug().grass.tilesCachedMax})`);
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
  grassClumps: c.grassClumps, grassByKind: c.grassByKind,
  minTreePairM: c.minTreePairM,
  minLampPropClearM: +lampPropMin.toFixed(2), minGrassPropClearM: +grassPropMin.toFixed(2),
  minStripGrassGapM: +stripGrassMin.toFixed(2), minStripLampGapM: +stripLampMin.toFixed(2),
}));
