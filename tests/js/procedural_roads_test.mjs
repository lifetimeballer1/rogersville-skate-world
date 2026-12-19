// Procedural phone roads: finished asphalt inside the ready gate.
// Regression (played 2026-12-19): ribbons draped DEM+0.02 under coarse
// terrain triangles (~59x82 m cells) — spawn stood on dirt over the
// Turner Lindsey centreline, pale strip in the distance, and the real
// road only arrived later via the Blender map swap.
import { readFileSync } from 'node:fs';
import { densifyRoadPts, terrainTriangleHeight, roadStyleFor, ROAD_LAYER_H, createRoadSurfaceSampler }
  from '../../web/road_geometry.js';

let n = 0, fails = 0;
const ok = (c, m) => { n++; if (!c) { fails++; console.error('FAIL', m); } };

// Densify: long segments subdivided to <=6 m, endpoints preserved.
const dense = densifyRoadPts([[0, 0], [100, 0], [100, 13]], 6);
ok(dense[0][0] === 0 && dense[dense.length - 1][1] === 13, 'densify keeps endpoints');
let maxSeg = 0;
for (let i = 1; i < dense.length; i++) {
  maxSeg = Math.max(maxSeg, Math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1]));
}
ok(maxSeg <= 6.0001, `densify max segment ${maxSeg.toFixed(2)}m <= 6m`);

// Terrain triangle height matches PlaneGeometry triangulation, and the
// road drape max(DEM, terrain)+layer sits above the drawn ground even
// where the triangle bulges metres over the DEM.
const grid = {
  cx: 0, cy: 0, w: 100, d: 100, segX: 1, segY: 1,
  heights: [[0, 4], [4, 0]], // saddle: triangle split matters
};
ok(Math.abs(terrainTriangleHeight(grid, -50, 50) - 0) < 1e-9, 'terrain NW node');
ok(Math.abs(terrainTriangleHeight(grid, 50, 50) - 4) < 1e-4, 'terrain NE node');
ok(Math.abs(terrainTriangleHeight(grid, 0, 0) - 4) < 1e-9, 'terrain centre on split (hypotenuse 4-4)');
// Point in first triangle (tx+ty<=1): h = 0 + tx*4 + ty*4.
ok(Math.abs(terrainTriangleHeight(grid, -25, 25) - 2) < 1e-9, 'terrain tri 1 interior');
// Point in second triangle.
ok(Math.abs(terrainTriangleHeight(grid, 25, -25) - 2) < 1e-9, 'terrain tri 2 interior');
const dem = () => 0.5; // DEM far below drawn bulge
for (const [x, y] of [[40, 40], [-40, -40], [0, 30], [30, 0]]) {
  const drape = Math.max(dem(x, y), terrainTriangleHeight(grid, x, y)) + ROAD_LAYER_H.asphalt;
  ok(drape > terrainTriangleHeight(grid, x, y), `road above drawn terrain at ${x},${y}`);
}
ok(ROAD_LAYER_H.shoulder < ROAD_LAYER_H.asphalt
  && ROAD_LAYER_H.asphalt < ROAD_LAYER_H.paint, 'layer heights ordered');

// Styles: Turner Lindsey (residential 6.5 m) fully finished; wide roads
// double yellow; service/track gravel with no paint.
const tl = roadStyleFor('residential', 6.5);
ok(tl.surface === 'asphalt' && tl.shoulder && tl.edgeLines && tl.centre === 'yellow-dashes',
  'residential 6.5m: asphalt+shoulder+edge lines+yellow dashes');
ok(roadStyleFor('primary', 11).centre === 'double-yellow', 'wide road double yellow');
ok(roadStyleFor('service', 4).surface === 'gravel'
  && roadStyleFor('track', 3.5).centre === 'none', 'service/track gravel, no paint');

// Wiring guards: roads built in buildWorld (inside gate), gate refuses
// ready without them, phone never waits on the Blender map for roads.
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
ok(game.includes("from './road_geometry.js'"), 'road_geometry imported');
ok(game.includes('paintHeightFn = (x, y) => proceduralTerrainHeight(x, y)'),
  'road drape = drawn terrain only (no floating slab)');
ok(game.includes('groundHeight = surfaceGroundHeight'),
  'feet/wheels ground = road surface authority');
ok(ROAD_LAYER_H.asphalt <= 0.035 && ROAD_LAYER_H.apron < ROAD_LAYER_H.shoulder,
  'minimal layer offsets, apron blends to terrain');
ok(game.includes("mesh.name = 'procedural-roads'") && game.includes('gated: true'),
  'chunked procedural road meshes built in gate');
ok(game.includes('if (!window.__rsw.proceduralRoads || !window.__rsw.proceduralRoads.built)'),
  'ready gate refuses reveal without finished roads');
ok(game.indexOf('proceduralRoads = {') < game.indexOf('loadScreen.ready()'),
  'roads built before tap-to-start');
ok(game.includes('visualGroundHeight'), 'driveway aprons drape with roads');
const placement = readFileSync(new URL('../../web/placement_consumer.js', import.meta.url), 'utf8');
ok(placement.includes('visualGroundHeight'),
  'apron seating uses visual ground height');

// Surface sampler: feet on asphalt, smooth shoulder blend, null off-road.
// Terrain bulges to 10 m; DEM would say 0 — sampler must follow drawn.
const surf = createRoadSurfaceSampler(
  [{ pts: [[-100, 0], [100, 0]], width: 6.5, surface: 'asphalt' }],
  () => 10);
ok(Math.abs(surf.sample(0, 0) - (10 + ROAD_LAYER_H.asphalt)) < 1e-9, 'centreline = terrain+asphalt');
ok(Math.abs(surf.sample(0, 3.2) - (10 + ROAD_LAYER_H.asphalt)) < 1e-9, 'asphalt edge still full height');
const blend = surf.sample(0, 3.7);
ok(blend > 10 + ROAD_LAYER_H.apron && blend < 10 + ROAD_LAYER_H.asphalt, 'shoulder blends down');
ok(Math.abs(surf.sample(0, 4.14) - (10 + ROAD_LAYER_H.apron)) < 0.002, 'blend ends at apron');
ok(surf.sample(0, 6) === null, 'off-road null -> drawn terrain');
let prev = surf.sample(0, 3.25), smooth = true;
for (let d = 3.25; d <= 4.14; d += 0.05) { const h = surf.sample(0, d); if (h > prev + 1e-9 || prev - h > 0.01) smooth = false; prev = h; }
ok(smooth, 'off-road transition smooth, no step');

console.log(`procedural_roads_test: ${n - fails}/${n} passed`);
process.exit(fails ? 1 : 0);
