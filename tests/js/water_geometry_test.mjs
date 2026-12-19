// Water lane: actual creek/river channel geometry, editable config.
// Run: node tests/js/water_geometry_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  buildWaterGeometry, normalizeWaterRecords, resolveWaterStyle,
  DEFAULT_WATER_CONFIG,
} from '../../web/water_geometry.js';

const town = JSON.parse(readFileSync(new URL('../../town.json', import.meta.url), 'utf8'));
const config = JSON.parse(readFileSync(
  new URL('../../data/game/water.json', import.meta.url), 'utf8'));

// DEM sampler identical to web/game.js sampleElevation.
const e = town.elevation;
const dem = (x, y) => {
  const fx = Math.max(0, Math.min(e.cols - 1.000001, (x - e.grid_min_m) / e.step_m));
  const fy = Math.max(0, Math.min(e.rows - 1.000001, (y - e.grid_min_m) / e.step_m));
  const ix = Math.floor(fx), iy = Math.floor(fy);
  const tx = fx - ix, ty = fy - iy;
  const h = e.heights_m;
  return (h[iy][ix] * (1 - tx) + h[iy][ix + 1] * tx) * (1 - ty)
    + (h[iy + 1][ix] * (1 - tx) + h[iy + 1][ix + 1] * tx) * ty;
};

// Records keep their identity through the exporter.
const records = normalizeWaterRecords(town.water);
assert.equal(records.length, 49);
assert.equal(records.filter(r => r.kind === 'water_line').length, 42);
assert.equal(records.filter(r => r.kind === 'water_area').length, 7);
// The big named water: real OSM reaches clipped to the backdrop rect,
// plus the Wheeler Lake shoreline inside the terrain rect.
for (const name of ['Elk River', 'Tennessee River', 'Second Creek',
                    'Wheeler Lake']) {
  assert.ok(records.some(r => r.name === name), `${name} record exists`);
}
assert.ok(records.every(r => r.pts.every(([x, y]) =>
  x >= -4937 && x <= 7501 && y >= -7613 && y <= 9823)),
  'no water record escapes the backdrop rect (town.bounds cannot grow)');
const firstCreek = records.find(r => r.name === 'First Creek');
assert.ok(firstCreek && firstCreek.water === 'river');
assert.equal(records.filter(r => r.name === 'Weaver Branch').length, 3);

// Editable config: name override wins over class, class over defaults.
assert.equal(resolveWaterStyle(firstCreek, config).width, 16);
assert.equal(resolveWaterStyle(
  records.find(r => r.name === 'Weaver Branch'), config).width, 6);
assert.equal(resolveWaterStyle(firstCreek, null).width,
  DEFAULT_WATER_CONFIG.overrides['First Creek'].width);
const wider = JSON.parse(JSON.stringify(config));
wider.overrides['First Creek'].width = 24;
assert.equal(resolveWaterStyle(firstCreek, wider).width, 24);

// Full build on the real town: every record produces geometry, finite, and
// the named creeks are real channels (stations, length, width), not ribbons.
const built = buildWaterGeometry(town.water, config, dem);
assert.ok(built.water.triangles > 5000, `water tris ${built.water.triangles}`);
assert.ok(built.bank.triangles > built.water.triangles, 'banks/bed exist');
assert.ok(built.water.positions.every(Number.isFinite));
assert.ok(built.bank.positions.every(Number.isFinite));
for (const s of built.stats) {
  assert.ok(s.triangles > 0, `${s.id} ${s.name} built nothing`);
}
const fc = built.stats.find(s => s.name === 'First Creek');
assert.ok(fc.length > 10000 && fc.width === 16 && fc.stations > 1000, JSON.stringify(fc));
const weaver = built.stats.filter(s => s.name === 'Weaver Branch');
assert.ok(weaver.reduce((a, s) => a + s.length, 0) > 1400);
assert.ok(weaver.every(s => s.width === 6));

// Channel cross-section on a synthetic straight stream over flat ground:
// water surface is one level below the banks, bed below the surface, and
// the surface width is the configured width (not the old flat 12 m).
const flat = buildWaterGeometry(
  [{ id: 't/1', kind: 'water_line', water: 'stream', name: 'Test Branch',
     pts: [[0, 0], [100, 0]] }],
  config, () => 10);
const ys = flat.water.positions.filter((_, i) => i % 3 === 1);
const zs = flat.water.positions.filter((_, i) => i % 3 === 2);
assert.ok(Math.max(...ys) < 10, 'surface below bank ground');
assert.ok(Math.max(...ys) - Math.min(...ys) < 0.01, 'surface is level on flat ground');
const surfaceWidth = Math.max(...zs) - Math.min(...zs);
assert.ok(Math.abs(surfaceWidth - 5) < 0.01, `stream width ${surfaceWidth}`);
const bankYs = flat.bank.positions.filter((_, i) => i % 3 === 1);
assert.ok(Math.min(...bankYs) < Math.min(...ys), 'bed below surface');
assert.ok(Math.max(...bankYs) >= 10 - 0.01, 'outer bank reaches real ground');

// River is wider than stream; disabling a class removes only that class.
const river = buildWaterGeometry(
  [{ id: 't/2', kind: 'water_line', water: 'river', name: '', pts: [[0, 0], [100, 0]] }],
  config, () => 10);
const rz = river.water.positions.filter((_, i) => i % 3 === 2);
assert.ok(Math.abs((Math.max(...rz) - Math.min(...rz)) - 14) < 0.01);
const noStreams = JSON.parse(JSON.stringify(config));
noStreams.classes.stream.enabled = false;
const filtered = buildWaterGeometry(town.water, noStreams, dem);
assert.ok(filtered.stats.filter(s => s.water === 'stream')
  .every(s => s.skipped === 'disabled'));
assert.ok(filtered.stats.find(s => s.name === 'First Creek').triangles > 0);

// Legacy bare-polyline town.json still renders.
const legacy = buildWaterGeometry([[[0, 0], [50, 0]], [[0, 0], [10, 0], [10, 10], [0, 0]]],
  null, () => 5);
assert.ok(legacy.water.triangles > 0 && legacy.bank.triangles > 0);

// Pond level is flat and below its shoreline ground.
const pond = records.find(r => r.id === 'osm/way/646465574');
const pondBuilt = buildWaterGeometry([pond], config, dem);
const pondYs = pondBuilt.water.positions.filter((_, i) => i % 3 === 1);
assert.ok(Math.max(...pondYs) - Math.min(...pondYs) < 0.01, 'pond surface flat');

// Impounded rivers pin to the pool level, and the Wheeler Lake ring
// triangulates inside its shoreline (no centroid-fan flooding).
for (const name of ['Tennessee River', 'Elk River', 'Wheeler Lake']) {
  const rec = records.find(r => r.name === name);
  const one = buildWaterGeometry([rec], config, dem);
  const ys = one.water.positions.filter((_, i) => i % 3 === 1);
  assert.ok(ys.length > 0 && Math.max(...ys) <= -32.2
    && Math.min(...ys) >= -32.3, `${name} surface at pool level`);
  assert.ok(one.stats[0].triangles > 0, `${name} built geometry`);
}
const wheeler = records.find(r => r.name === 'Wheeler Lake');
const wheelerBuilt = buildWaterGeometry([wheeler], config, dem);
assert.ok(wheelerBuilt.water.triangles >= wheeler.pts.length - 8,
  'Wheeler ring fully triangulated');
const second = built.stats.filter(s => s.name === 'Second Creek');
assert.ok(second.reduce((a, s) => a + s.length, 0) > 12000
  && second.every(s => s.width === 20), 'Second Creek real reach, 20 m');

console.log(`water_geometry_test PASS water=${built.water.triangles} `
  + `bank=${built.bank.triangles} firstCreek=${fc.length}m/${fc.width}m `
  + `weaver=${weaver.reduce((a, s) => a + s.length, 0)}m`);
