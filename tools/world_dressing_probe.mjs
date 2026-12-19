// World dressing probe: placement validator, Q0/Q1/Q2 cost at spawn and base,
// and worst update() frame time on a Q1 ride.
// Run: node tools/world_dressing_probe.mjs
import { readFileSync } from 'node:fs';
import * as THREE from '../web/three.module.js';
import {
  buildWorldDressingModel, validateWorldDressingModel, createWorldDressing,
  buildGrassGeometry, GRASS_TIER_COUNTS, GRASS_RADIUS_M, GRASS_REBUILD_M,
} from '../web/world_dressing.js';

const load = (p) => JSON.parse(readFileSync(new URL('../' + p, import.meta.url), 'utf8'));
const town = load('town.json');
const layout = load('data/game/layout_corridor.json');
const scatter = load('data/game/zone_scatter.json');
const placement = load('data/game/placement.json');

const model = buildWorldDressingModel({ town, layout, scatter, placement });
const report = validateWorldDressingModel(model);
console.log('=== PLACEMENT ===');
console.log(JSON.stringify(report.counts));
console.log('violations', report.violations.length, JSON.stringify(report.violations.slice(0, 5)));
// Lamp gaps over 40 m: prove each is blocked (no legal interior spot).
{
  const byRoad = new Map();
  for (const l of model.lamps) {
    if (!byRoad.has(l.roadId)) byRoad.set(l.roadId, []);
    byRoad.get(l.roadId).push(l);
  }
  const big = [];
  for (const list of byRoad.values()) {
    list.sort((a, b) => a.s - b.s);
    for (let i = 1; i < list.length; i++) {
      const gap = list[i].s - list[i - 1].s;
      if (gap > 40) big.push({ road: list[i].road, a: +list[i - 1].s.toFixed(1), b: +list[i].s.toFixed(1), gap: +gap.toFixed(1) });
    }
  }
  console.log('gaps>40', JSON.stringify(big));
}

const scene = new THREE.Scene();
const authority = { height: () => 2, register: () => () => {} };
const wd = createWorldDressing({
  scene, town, layout, scatter, placement, groundAuthority: authority, quality: 0,
});
const tallTris = buildGrassGeometry('tall').getAttribute('position').count / 3;
const dryTris = buildGrassGeometry('dry').getAttribute('position').count / 3;
const grassTris = (dbg) => dbg.grass.tall * tallTris + dbg.grass.dry * dryTris;

function measure(label, x, y) {
  console.log(`\n=== ${label} @ (${x}, ${y}) ===`);
  const rows = {};
  for (const q of [0, 1, 2]) {
    wd.setQuality(q);
    wd.update({ x, y }, 0.016);
    const d = wd.debug();
    const gt = grassTris(d);
    rows['Q' + q] = {
      drawCalls: d.drawCalls,
      tris: d.visibleTriangles + gt,
      cellTris: d.visibleTriangles,
      grassTris: gt,
      instances: d.visibleInstances + d.grass.tall + d.grass.dry,
      grass: { tall: d.grass.tall, dry: d.grass.dry, caps: d.grass.caps, radiusM: d.grass.radiusM, tilesCached: d.grass.tilesCached },
    };
    console.log(`Q${q} drawCalls=${d.drawCalls} tris=${rows['Q' + q].tris} (cells ${d.visibleTriangles} + grass ${gt}) instances=${rows['Q' + q].instances} grass tall=${d.grass.tall}/${d.grass.caps.tall} dry=${d.grass.dry}/${d.grass.caps.dry} cellsVisible=${d.cellsVisible} tilesCached=${d.grass.tilesCached}`);
  }
  return rows;
}
const spawn = measure('spawn', 26, -630);
const base = measure('base', 2196, -2446);

// Worst update() frame on a Q1 ride: spawn -> base, 12 m/s at 60 fps.
// Warm up at spawn first (that is the one-off first fill, measured alone).
console.log('\n=== Q1 ride frame time (spawn -> base, 12 m/s, dt=1/60) ===');
wd.setQuality(1);
{
  const t0 = performance.now();
  wd.update({ x: 26, y: -630 }, 0.016);
  console.log('first-fill at spawn ms=' + (performance.now() - t0).toFixed(1)
    + ' tilesCached=' + wd.debug().grass.tilesCached);
}
{
  const ax = 26, ay = -630, bx = 2196, by = -2446;
  const dist = Math.hypot(bx - ax, by - ay);
  const speed = 12, dt = 1 / 60;
  const frames = Math.ceil(dist / (speed * dt));
  const ms = [];
  let rebuilds = 0;
  let lastFocus = null;
  for (let i = 0; i < frames; i++) {
    const t = Math.min(1, (i * speed * dt) / dist);
    const x = ax + (bx - ax) * t, y = ay + (by - ay) * t;
    const t0 = performance.now();
    wd.update({ x, y }, dt);
    const el = performance.now() - t0;
    ms.push(el);
    // Count rebuilds via grass focus change.
    const fx = wd.debug().grass.focus.x;
    if (lastFocus !== null && fx !== lastFocus) rebuilds += 1;
    lastFocus = fx;
  }
  const sorted = [...ms].sort((a, b) => a - b);
  const pct = (p) => sorted[Math.min(sorted.length - 1, Math.floor(p * sorted.length))];
  console.log(JSON.stringify({
    frames, distanceM: +dist.toFixed(1), rebuilds,
    rebuildEveryM: GRASS_REBUILD_M,
    meanMs: +(ms.reduce((a, b) => a + b, 0) / ms.length).toFixed(3),
    p50Ms: +pct(0.5).toFixed(3), p95Ms: +pct(0.95).toFixed(3), p99Ms: +pct(0.99).toFixed(3),
    worstMs: +Math.max(...ms).toFixed(3),
    top5Ms: ms.map((v, i) => +v.toFixed(3)).sort((a, b) => b - a).slice(0, 5),
    tilesCached: wd.debug().grass.tilesCached, tilesCachedMax: wd.debug().grass.tilesCachedMax,
  }));
}

// Memory: instanceMatrix bytes + geometry triangles for the whole layer.
{
  let matrixBytes = 0, meshes = 0, instances = 0;
  wd.group.traverse(o => {
    if (o.isInstancedMesh) {
      meshes += 1; instances += o.instanceMatrix.count;
      matrixBytes += o.instanceMatrix.array.byteLength;
    }
  });
  const d = wd.debug();
  console.log('\n=== MEMORY ===');
  console.log(JSON.stringify({
    instancedMeshes: meshes, totalInstanceSlots: instances, instanceMatrixBytes: matrixBytes,
    geometryTris: d.geometryTris, grassMaxTris: d.trianglesMemory.grassMax,
    tilesCachedMax: d.grass.tilesCachedMax,
  }));
}
wd.dispose();
