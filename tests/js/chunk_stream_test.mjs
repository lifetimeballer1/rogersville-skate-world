// Spatial chunk streaming, hysteresis, frustum culling, and LOD.
// Run: node tests/js/chunk_stream_test.mjs
import assert from 'node:assert/strict';
import {
  CHUNK_SIZE_M, PHONE_LOAD_RADIUS_M, PHONE_UNLOAD_RADIUS_M,
  chunkCoord, chunkKey, chunkCentre, chunksInRadius, lodForDistance,
  sphereInFrustum, createChunkStreamer, radiiForDevice,
} from '../../web/chunk_stream.js';

let checks = 0;
const ok = (cond, msg) => { checks++; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks++; assert.equal(a, b, msg); };

eq(chunkKey(2, -3), '2,-3', 'chunk keys are i,j');
eq(chunkCoord(0, 0, 80).i, 0);
eq(chunkCoord(79.9, -0.1, 80).j, -1);
const c = chunkCentre(1, 2, 80);
eq(c[0], 120); eq(c[1], 200);

const near = chunksInRadius(0, 0, 100, 80);
ok(near.length >= 4, `radius query returns a neighbourhood (${near.length})`);
ok(near[0].dist <= near[near.length - 1].dist, 'radius query is nearest-first');
ok(near.every(ch => ch.dist <= 100 + 80 * Math.SQRT1_2), 'every returned chunk intersects the radius');

eq(lodForDistance(10), 'high');
eq(lodForDistance(120), 'mid');
eq(lodForDistance(250), 'low');
eq(lodForDistance(900), 'culled');

const openPlanes = [
  { nx: 1, ny: 0, nz: 0, d: 1000 },
  { nx: -1, ny: 0, nz: 0, d: 1000 },
  { nx: 0, ny: 1, nz: 0, d: 1000 },
  { nx: 0, ny: -1, nz: 0, d: 1000 },
  { nx: 0, ny: 0, nz: 1, d: 1000 },
  { nx: 0, ny: 0, nz: -1, d: 1000 },
];
ok(sphereInFrustum(openPlanes, 0, 0, 0, 1), 'sphere at origin is inside a wide frustum');
const tight = [
  { nx: 1, ny: 0, nz: 0, d: 0 },
  { nx: -1, ny: 0, nz: 0, d: -50 },
  { nx: 0, ny: 1, nz: 0, d: 1000 },
  { nx: 0, ny: -1, nz: 0, d: 1000 },
  { nx: 0, ny: 0, nz: 1, d: 1000 },
  { nx: 0, ny: 0, nz: -1, d: 1000 },
];
ok(!sphereInFrustum(tight, -80, 0, 0, 5), 'sphere behind the left plane is culled');

const phone = radiiForDevice(true);
ok(phone.load <= 240, 'phone load radius stays at the crash-budget cap');
ok(phone.unload > phone.load, 'unload radius is larger than load radius (hysteresis)');
ok(PHONE_UNLOAD_RADIUS_M > PHONE_LOAD_RADIUS_M);

// --- streaming around the player ------------------------------------------
const events = [];
const streamer = createChunkStreamer({
  cellSize: 80, loadRadiusM: 160, unloadRadiusM: 240,
  lodHighM: 90, lodMidM: 160, lodLowM: 240, frameBudget: 64,
});
for (let i = -8; i <= 8; i++) {
  for (let j = -8; j <= 8; j++) {
    const key = chunkKey(i, j);
    streamer.register(key, {
      centre: chunkCentre(i, j, 80),
      activate() { events.push('load:' + key); },
      deactivate() { events.push('unload:' + key); },
    });
  }
}
eq(streamer.size, 17 * 17, 'registers the whole test grid');

let stats = streamer.update({ x: 0, y: 0 });
ok(stats.loaded > 0, `chunks load around the player (${stats.loaded})`);
ok(stats.loaded < streamer.size, `the whole map is not loaded at once (${stats.loaded} of ${streamer.size})`);
ok(stats.active === stats.loaded, 'active count matches loaded count');
const loadedAtOrigin = stats.loaded;
const originKeys = new Set(streamer.debug().keys);

// Walk one cell east: new chunks appear, far west chunks release.
stats = streamer.update({ x: 90, y: 0 });
ok(stats.loaded > 0 && stats.loaded < streamer.size, 'moving keeps the loaded set bounded');
const afterMove = new Set(streamer.debug().keys);
ok([...afterMove].some(k => !originKeys.has(k)), 'crossing a boundary activates new chunks');

// Hysteresis: step just inside the unload band and back; no thrash unload
// of a chunk that is still inside unload radius.
const hysteresis = createChunkStreamer({
  cellSize: 80, loadRadiusM: 100, unloadRadiusM: 180, frameBudget: 64,
});
let loads = 0, unloads = 0;
hysteresis.register('1,0', {
  centre: chunkCentre(1, 0, 80),
  activate() { loads++; },
  deactivate() { unloads++; },
});
hysteresis.update({ x: 0, y: 0 });
eq(loads, 1, 'chunk inside load radius activates');
hysteresis.update({ x: -40, y: 0 }); // centre 120; dist from -40 is 160 < 180
eq(unloads, 0, 'chunk inside the unload radius stays loaded (hysteresis)');
hysteresis.update({ x: -120, y: 0 }); // dist 240 > 180
eq(unloads, 1, 'chunk outside the unload radius deactivates');
hysteresis.update({ x: -120, y: 0 });
eq(unloads, 1, 'a second update does not leak extra unloads');
hysteresis.dispose();
eq(hysteresis.activeCount, 0, 'dispose releases remaining chunks');

// Frame budget spreads activations.
const slow = createChunkStreamer({
  cellSize: 80, loadRadiusM: 200, unloadRadiusM: 260, frameBudget: 2,
});
for (let i = -4; i <= 4; i++) {
  for (let j = -4; j <= 4; j++) {
    slow.register(chunkKey(i, j), { centre: chunkCentre(i, j, 80) });
  }
}
const first = slow.update({ x: 0, y: 0, budget: 2 });
ok(first.activated <= 2, `first frame activates at most the budget (${first.activated})`);
ok(first.pending > 0, 'leftover activations wait for later frames');
let guard = 0;
let last = first;
while (last.pending > 0 && guard++ < 80) last = slow.update({ x: 0, y: 0, budget: 2 });
ok(last.pending === 0, 'budgeted streaming eventually fills the load radius');
ok(last.loaded < slow.size, 'budgeted fill still does not load the whole grid');

// Frustum + LOD: a chunk behind the camera is culled even if in range.
const culled = [];
const view = createChunkStreamer({
  cellSize: 80, loadRadiusM: 300, unloadRadiusM: 360,
  lodHighM: 90, lodMidM: 160, lodLowM: 300, keepNearM: 20, frameBudget: 64,
});
view.register('0,0', {
  centre: [0, 0],
  setVisible(vis, lod) { culled.push({ key: '0,0', vis, lod }); },
});
view.register('3,0', {
  centre: chunkCentre(3, 0, 80),
  setVisible(vis, lod) { culled.push({ key: '3,0', vis, lod }); },
});
view.register('-3,0', {
  centre: chunkCentre(-3, 0, 80),
  setVisible(vis, lod) { culled.push({ key: '-3,0', vis, lod }); },
});
// Looking toward +X: left plane x>=0 so the west chunk is off-camera.
const lookPosX = [
  { nx: 1, ny: 0, nz: 0, d: 0 },
  { nx: -1, ny: 0, nz: 0, d: 400 },
  { nx: 0, ny: 1, nz: 0, d: 400 },
  { nx: 0, ny: -1, nz: 0, d: 400 },
  { nx: 0, ny: 0, nz: 1, d: 400 },
  { nx: 0, ny: 0, nz: -1, d: 400 },
];
const viewStats = view.update({ x: 0, y: 0, planes: lookPosX });
ok(viewStats.loaded >= 2, 'in-range chunks load before culling');
ok(viewStats.frustumCulled >= 1, `off-camera chunks are frustum culled (${viewStats.frustumCulled})`);
ok(viewStats.visible < viewStats.loaded, 'visible chunks are fewer than loaded chunks');
ok(viewStats.high + viewStats.mid + viewStats.low + viewStats.culled === viewStats.loaded,
  'every loaded chunk is assigned an LOD band');
const west = view.chunk('-3,0');
ok(west && west.loaded, 'off-camera chunk can stay loaded inside the radius');
ok(west && west.visible === false, 'off-camera chunk is not rendered');
const east = view.chunk('3,0');
ok(east && (east.lod === 'low' || east.lod === 'mid' || east.lod === 'high'),
  `in-frustum far chunk gets a distance LOD (${east && east.lod})`);

ok(CHUNK_SIZE_M === 80, 'default cell size is 80 m');

// Millisecond cap: a slow activate still loads the nearest chunk, then
// leaves the rest pending so one hydrate cannot stretch the whole frame.
const timed = createChunkStreamer({
  cellSize: 80, loadRadiusM: 200, unloadRadiusM: 260, frameBudget: 8, timeBudgetMs: 1,
});
for (let i = -3; i <= 3; i++) {
  for (let j = -3; j <= 3; j++) {
    timed.register(chunkKey(i, j), {
      centre: chunkCentre(i, j, 80),
      activate() {
        const start = Date.now();
        while (Date.now() - start < 3) { /* simulate a slow hydrate */ }
      },
    });
  }
}
const timedFirst = timed.update({ x: 0, y: 0, budget: 8, timeBudget: 1 });
ok(timedFirst.activated >= 1, 'time budget still activates the nearest chunk');
ok(timedFirst.activated < 8, `time budget stops extra hydrates in one frame (${timedFirst.activated})`);
ok(timedFirst.pending > 0, 'slow leftover hydrates wait for later frames');
let timedGuard = 0;
let timedLast = timedFirst;
while (timedLast.pending > 0 && timedGuard++ < 80) {
  timedLast = timed.update({ x: 0, y: 0, budget: 8, timeBudget: 1 });
}
ok(timedLast.pending === 0, 'time-sliced streaming eventually fills the load radius');
timed.dispose();

let disposed = 0;
const cleaner = createChunkStreamer({
  cellSize: 80, loadRadiusM: 100, unloadRadiusM: 140, frameBudget: 8, timeBudgetMs: 0,
});
cleaner.register('1,0', {
  centre: chunkCentre(1, 0, 80),
  dispose() { disposed++; },
});
cleaner.update({ x: 0, y: 0 });
cleaner.update({ x: -200, y: 0 });
eq(disposed, 1, 'release calls the optional chunk dispose hook');
cleaner.dispose();

// Wide road ribbons: LOD uses distance to the surface, not the far centre.
const wide = createChunkStreamer({
  cellSize: 80, loadRadiusM: 240, unloadRadiusM: 310,
  lodHighM: 90, lodMidM: 150, lodLowM: 240, frameBudget: 8,
});
wide.register('road-far-centre', {
  centre: [400, 0], radius: 420,
});
const wideStats = wide.update({ x: 0, y: 0 });
const wideChunk = wide.chunk('road-far-centre');
ok(wideChunk && wideChunk.loaded, 'wide ribbon whose centre is far still loads when the surface is near');
ok(wideChunk && wideChunk.lod !== 'culled', `wide ribbon under the player is not LOD-culled (${wideChunk && wideChunk.lod})`);
ok(wideStats.visible >= 1, 'wide ribbon stays visible when the player stands on it');
wide.dispose();

console.log(`chunk_stream_test PASS (${checks} checks)`, JSON.stringify({
  loadedAtOrigin, afterMove: stats.loaded, view: viewStats,
}));
