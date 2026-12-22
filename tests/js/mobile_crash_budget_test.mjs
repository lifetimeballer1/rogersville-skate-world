// Mobile crash budget census: phone building triangles inside the mobile
// view radius, preload model weight, and governor/scatter guards must stay
// under budget (was 3.5-4.1M tris at 700 m; rung 2 after the 2026-12-18
// "crashing again" report starts phones at 240 m, governor floor 200 m).
import assert from 'node:assert';
import { readFileSync, existsSync, statSync } from 'node:fs';
import {
  LAYOUT_MOBILE_VIEW_RADIUS_M, LAYOUT_MOBILE_INK_RADIUS_M,
  LAYOUT_MOBILE_GOVERNOR_RADIUS_M, LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M,
  LAYOUT_VIEW_RADIUS_M,
} from '../../web/layout_visual_consumer.js';
import { AMBIENT_QUALITY_CAPS } from '../../web/ambient_air.js';
import { MODEL_IDS } from '../../web/model_pack.js';
import { sanitizeScatter, nearestPlacements } from '../../web/zone_scatter.js';

let checks = 0;
const ok = (cond, msg) => { checks++; assert.ok(cond, msg); };

ok(LAYOUT_MOBILE_VIEW_RADIUS_M <= 240, 'phone radius rung-2 cap');
ok(LAYOUT_MOBILE_INK_RADIUS_M <= 140, 'phone ink radius cap');
ok(LAYOUT_MOBILE_GOVERNOR_RADIUS_M < LAYOUT_MOBILE_VIEW_RADIUS_M,
  'governor can shrink below phone start radius');
ok(LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M < LAYOUT_MOBILE_INK_RADIUS_M);
ok(LAYOUT_VIEW_RADIUS_M > LAYOUT_MOBILE_VIEW_RADIUS_M, 'desktop unchanged');
// Phone particle ceilings: Q0 is the phone boot tier, Q1 the budget tier.
ok(AMBIENT_QUALITY_CAPS[0] <= 60 && AMBIENT_QUALITY_CAPS[1] <= 150,
  'ambient air phone caps');
// vfx.js imports bare 'three', so lock its caps from source text.
const vfxSrc = readFileSync('web/vfx.js', 'utf8');
ok(vfxSrc.includes('VFX_PHONE_PARTICLE_BUDGET = 900'),
  'event particles phone budget cap');
ok(vfxSrc.includes('{ glow: 120, solid: 180, streak: 60 }'),
  'event particles phone boot cap 360');
const gbSrc = readFileSync('web/graphic_black.js', 'utf8');
ok(gbSrc.includes('SHAFT_CAP = 4'), 'Graphic Black shaft cap is 4');
ok(gbSrc.includes('SHAFT_QUALITY_CAPS = Object.freeze([2, 3, 4])'),
  'phone Graphic Black shafts stay at 2');
ok(!gbSrc.includes('WebGLRenderTarget'), 'Graphic Black adds no render target');

const doc = JSON.parse(readFileSync('data/game/layout_corridor.json', 'utf8'));
function glbInfo(id) {
  const p = `models/${id}/${id}.glb`;
  if (!existsSync(p)) return { bytes: 0, tris: 0, ink: 0, texPx: 0 };
  const d = readFileSync(p);
  const ln = d.readUInt32LE(12);
  const j = JSON.parse(d.subarray(20, 20 + ln).toString());
  let tris = 0, ink = 0;
  for (const m of j.meshes || []) for (const pr of m.primitives) {
    const a = j.accessors[pr.indices ?? pr.attributes.POSITION];
    const t = Math.floor(a.count / 3);
    tris += t;
    const mat = j.materials && j.materials[pr.material];
    if (mat && mat.name === 'ink') ink += t;
  }
  let texPx = 0;
  const binOff = 20 + ln + 8;
  for (const im of j.images || []) {
    const bv = j.bufferViews[im.bufferView];
    const off = binOff + (bv.byteOffset || 0);
    if (d[off] === 0x89) texPx += d.readUInt32BE(off + 16) * d.readUInt32BE(off + 20);
  }
  return { bytes: d.length, tris, ink, texPx };
}
const info = {};
for (const p of doc.placements) info[p.modelId] ??= glbInfo(p.modelId);

// Submitted building tris at phone radius: paint everywhere in radius,
// ink only inside the ink radius (the consumer drops ink cells beyond it).
for (const [name, x, y] of [
  ['spawn', 26, -630], ['home1205', 154, -683],
  ['strip', 2180, -2650], ['stripTest', 2196, -2446],
  ['downtown', 2300, -2600],
]) {
  for (const [label, radius, inkRadius] of [
    ['phone', LAYOUT_MOBILE_VIEW_RADIUS_M, LAYOUT_MOBILE_INK_RADIUS_M],
    ['governor', LAYOUT_MOBILE_GOVERNOR_RADIUS_M, LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M],
  ]) {
    const near = doc.placements.filter(p =>
      Math.hypot(p.anchor[0] - x, p.anchor[1] - y) <= radius);
    const submitted = near.reduce((n, p) => {
      const v = info[p.modelId];
      const d = Math.hypot(p.anchor[0] - x, p.anchor[1] - y);
      return n + (v.tris - v.ink) + (d <= inkRadius ? v.ink : 0);
    }, 0);
    console.log(name, label, near.length, 'buildings', submitted, 'submitted tris');
    ok(submitted < 700_000,
      `${name} ${label} mobile building tris ${submitted} over budget`);
  }
}

// Preload census: models ensured before/around first frame. Budgets are
// set just above the 2026-12-18 census so density creep fails loudly
// instead of crashing a phone. Texture MP is the GPU-upload risk if every
// template renders; GLB MB is download + JS-heap parse weight.
function preloadBudget(name, ids, maxMb, maxMp) {
  const uniq = [...new Set(ids.filter(Boolean))];
  let bytes = 0, texPx = 0;
  for (const id of uniq) {
    const v = glbInfo(id);
    bytes += v.bytes; texPx += v.texPx;
  }
  const mb = bytes / 1048576, mp = texPx / 1e6;
  console.log(name, uniq.length, 'models', mb.toFixed(1), 'MB GLB', mp.toFixed(1), 'MP tex');
  ok(mb <= maxMb, `${name} preload ${mb.toFixed(1)}MB over ${maxMb}MB budget`);
  ok(mp <= maxMp, `${name} preload textures ${mp.toFixed(1)}MP over ${maxMp}MP budget`);
  return uniq;
}
const BOOT_SPAWN = [26, -630];
const DOWNTOWN_BOOT = [2279, -3050];
const nearSpawn = (anchor, r) => Array.isArray(anchor)
  && Math.hypot(anchor[0] - BOOT_SPAWN[0], anchor[1] - BOOT_SPAWN[1]) <= r;
const nearDowntown = (anchor) => Array.isArray(anchor)
  && Math.hypot(anchor[0] - DOWNTOWN_BOOT[0], anchor[1] - DOWNTOWN_BOOT[1]) <= 500;
const layoutIds = preloadBudget('layout preload',
  doc.placements.map(p => p.modelId), 9, 11);
// Phone layout gate: near spawn (600 m) OR the downtown strip (500 m around
// [2279, -3050]) — the same predicate as game.js layoutVisualReady.
const layoutGateIds = preloadBudget('layout gate (phone)',
  doc.placements.filter(p => nearSpawn(p.anchor, 600) || nearDowntown(p.anchor))
    .map(p => p.modelId), 6.5, 8.5);
const overrides = JSON.parse(readFileSync('data/game/building_overrides.json', 'utf8'));
// Building overrides preload only near-spawn models; the rest stream by
// proximity as the player walks to them. 24 MP cap stays fixed.
const overridePreloadIds = (overrides.buildings || [])
  .filter(b => nearSpawn(b.anchor, 700)).map(b => b.id);
preloadBudget('building overrides preload', overridePreloadIds, 20, 24);
const placement = JSON.parse(readFileSync('data/game/placement.json', 'utf8'));
preloadBudget('placement cars preload',
  (placement.parked_cars || []).map(c => c.model_id), 3, 1);
const placementGateIds = preloadBudget('placement cars gate (phone)',
  (placement.parked_cars || []).filter(c => nearSpawn(c.anchor, 600))
    .map(c => c.model_id), 1.2, 0.8);
ok(layoutIds.length <= 14, 'layout template count creep');
// Baked ground grid is retained whole (Int16Array); lock its size class.
ok(statSync('web/ground.bin').size <= 13 * 1048576, 'ground.bin size creep');

// Governor radius rung must stay reachable on phones: it cannot be tied
// to the shadow rung, because phones boot with shadows already off.
const game = readFileSync('web/game.js', 'utf8');
ok(game.includes('govRadiusShrunk'), 'governor radius rung exists');
ok(game.indexOf('!govRadiusShrunk') < game.indexOf('!govShadowOff) {'),
  'radius rung runs before shadow rung');
ok(game.includes('if (placement) placement.setViewRadius(viewR)'),
  'governor shrinks parked cars with buildings');
// Scatter must stream only nearby models, never ensure the whole set.
const scatter = readFileSync('web/zone_scatter.js', 'utf8');
ok(!scatter.includes('placements.map(p => p.modelId)'),
  'scatter does not preload every model');
ok(scatter.includes('ensureModels(want)'), 'scatter ensures active set only');

// --- Phone boot gate (2026-12-18 "crashing loading in", 2026-12-22 census) ---
// First frame may only wait on near-spawn essentials. The 2026-12-22 phone
// probe at load-screen ready fetched 46 GLBs / 11.63 MB / 14.4 MP: boot items,
// the layout gate (near spawn 600 m OR near downtown 500 m), placement cars,
// loadCars(), rider/skate/sedan, the zone-scatter active set, road
// infrastructure, the anim pack and the Hollow. Nature (7 models) and the
// deferred raider/weapon/tool/night-prop set trickle after the title and are
// budgeted separately below.
const scatterDoc = JSON.parse(readFileSync('data/game/zone_scatter.json', 'utf8'));
const scatterActive = nearestPlacements(
  sanitizeScatter(scatterDoc, null).placements,
  BOOT_SPAWN[0], BOOT_SPAWN[1], 170, 24).map(p => p.modelId);
const bootItemIds = [
  MODEL_IDS.baseHouse,
  ...Object.values(MODEL_IDS.loot),
  ...Object.values(MODEL_IDS.base),
  ...Object.values(MODEL_IDS.entrance),
];
const carLoadIds = [...new Set(Object.values(MODEL_IDS.parkedCars))];
const bootGateIds = [
  ...bootItemIds,
  ...overridePreloadIds,
  ...layoutGateIds,
  ...placementGateIds,
  ...carLoadIds,
  'rider-a-slate', 'skateboard', 'sedan',
  ...scatterActive,
  ...Object.values(MODEL_IDS.road),
  'anim-pack-19',
  MODEL_IDS.hollow,
];
const gate = preloadBudget('phone boot gate', bootGateIds, 12.5, 16);
ok(gate.length <= 50, `phone boot gate ${gate.length} models over budget`);
ok(gate.length === 46, `phone boot gate census drifted: ${gate.length} models (expected 46)`);
ok(!bootGateIds.includes('gun-pistol') && !bootGateIds.includes('gun-shotgun')
  && !bootGateIds.includes('gun-rifle'), 'firearms stay off the phone boot gate');
// Post-ready trickle sets: loaded after the title on phones, never part of
// the first-frame gate, but still capped so density creep fails loudly.
const natureIds = preloadBudget('nature trickle', Object.values(MODEL_IDS.nature), 1.0, 1.5);
const deferredIds = preloadBudget('deferred items trickle', [
  ...Object.values(MODEL_IDS.raiders),
  ...Object.values(MODEL_IDS.weapons),
  ...Object.values(MODEL_IDS.tools),
  ...Object.values(MODEL_IDS.nightProps),
], 3.5, 4);
ok(natureIds.every(id => !gate.includes(id)), 'nature stays off the pre-first-frame gate');
ok(deferredIds.every(id => !gate.includes(id)), 'raiders/weapons/night props stay off the pre-first-frame gate');
// Source guards: the diet must not silently regress to ensure-everything.
ok(game.includes('maxConcurrent: 3'), 'phone GLB parse concurrency capped at 3');
ok(!game.includes("queueBootTrickle('blender-map'") && game.includes('blenderMapSkippedPhone'),
  'phone skips the Blender map (crash budget)');
ok(!game.includes("queueBootTrickle('ground-grid'") && game.includes('if (!PHONE_BOOT) loadGroundGrid()'),
  'phone skips the ground grid');
ok(!game.includes("queueBootTrickle('far-overrides'"), 'far overrides are not trickled at boot');
ok(game.includes('function updateBuildingOverridesNear'), 'overrides load by proximity');
ok(game.includes('OVERRIDE_PRELOAD_RADIUS_M'), 'overrides preload radius defined');
ok(!game.includes(": placements.map(p => p.id)"), 'overrides are not all preloaded');
ok(game.includes("queueBootTrickle('far-layout+interiors'"), 'far layout trickles');
ok(game.includes("PHONE_BOOT ? ['skate', 'car']"), 'phone vehicles deferred');
ok(game.includes('startBootTrickle();'), 'trickle starts after title');
// Concurrency cap actually caps: fake loader, 10 ids, cap 3.
const { createModelPack } = await import('../../web/model_pack.js');
let live = 0, peak = 0;
const pack = createModelPack({
  maxConcurrent: 3,
  fetch: async () => ({
    ok: true,
    json: async () => ({ models: Array.from({ length: 10 }, (_, i) => 'm' + i) }),
  }),
  loader: {
    loadAsync: async () => {
      live++; peak = Math.max(peak, live);
      await new Promise(r => setTimeout(r, 5));
      live--;
      return { scene: { userData: {} }, animations: [] };
    },
  },
});
await pack.ensure(Array.from({ length: 10 }, (_, i) => 'm' + i));
ok(peak <= 3, `GLB parse peak concurrency ${peak} over cap 3`);
ok(pack.report().peakInFlight <= 3, 'model pack reports capped peak');

console.log(`mobile_crash_budget PASS (${checks} checks)`);
