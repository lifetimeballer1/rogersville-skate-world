// Lane 2 — Layout A zone density + scatter (new assets only).
//
// Five Layout A zones carry a prop-spacing band and a hard cap. Scatter
// placements are pre-generated deterministically by
// tools/build_zone_scatter.py from the actual town.json roads (roads are
// read-only; nothing here edits them) into data/game/zone_scatter.json.
// Every modelId must be a modeled GLB in models/manifest.json: ref-only
// ids (sheet exists, no GLB) are rejected at runtime, never substituted
// with an old/procedural stand-in.
//
// Phone budget: the consumer only clones GLBs near the player
// (<= ACTIVE_RADIUS_M, <= ACTIVE_CAP active), reseats on the ground
// authority, and drops clones as the player moves away. No colliders:
// scatter props are dressing, so they can never create the invisible-
// wall / sink-into-ground class of bug. Failure is a missing dressing
// layer, never a dead game.

import * as THREE from './three.module.js';
import { collapseStaticClone } from './static_batch.js';

export const ACTIVE_RADIUS_M = 260;
export const ACTIVE_CAP = 40;
export const ROAD_CLEAR_M = 8;       // AGENTS.md placement guard
export const BUILDING_CLEAR_M = 11;  // AGENTS.md placement guard
export const SPAWN_1295 = Object.freeze({ x: 26, y: -630 });
export const HOME_1205 = Object.freeze({ x: 150, y: -685 });
export const KEEP_CLEAR = Object.freeze([
  { ...SPAWN_1295, clearM: 30, id: 'spawn-1295' },
  { ...HOME_1205, clearM: 30, id: 'home-1205' },
]);

// Spacing bands are the Layout A plan's frontage targets; caps are the
// phone/perf ceiling that wins when a zone has more road than budget.
export const ZONES = Object.freeze([
  { id: 'homestead', name: 'Turner Lindsey Homestead', order: 0, risk: 1,
    propSpacingM: [25, 60], cap: 180, cluster: 'yard',
    pool: [['base-fence', 3], ['base-gate', 1], ['base-garden-plot', 2],
           ['loot-crate', 3], ['loot-toolbox', 2], ['bicycle', 1]] },
  { id: 'farm-belt', name: 'South Farm Belt', order: 1, risk: 2,
    propSpacingM: [20, 50], cap: 160, cluster: 'field-edge',
    pool: [['base-garden-plot', 2], ['base-fence', 2], ['loot-crate', 3],
           ['loot-fuelcan', 2], ['item-wood', 2], ['bicycle', 1]] },
  { id: 'strip-downtown', name: 'US-72 Strip / Downtown', order: 2, risk: 3,
    propSpacingM: [8, 15], cap: 260, cluster: 'frontage',
    pool: [['loot-crate', 4], ['loot-duffel', 3], ['loot-fridge', 1],
           ['prop-quarantine-barricade', 2], ['prop-burned-car', 1],
           ['bicycle', 2], ['prop-town-sign', 1]] },
  { id: 'lake-shallows', name: 'East / Lake Shallows', order: 3, risk: 3,
    propSpacingM: [20, 50], cap: 120, cluster: 'shore',
    pool: [['loot-crate', 3], ['loot-duffel', 2], ['loot-fuelcan', 2],
           ['bicycle', 1], ['base-campfire', 1]] },
  { id: 'north-woods', name: 'North Woods / County 92', order: 4, risk: 3,
    propSpacingM: [25, 60], cap: 180, cluster: 'grove',
    pool: [['loot-crate', 3], ['loot-toolbox', 2], ['item-wood', 3],
           ['prop-quarantine-barricade', 1], ['base-barricade', 1]] },
]);
export const ZONE_BY_ID = Object.freeze(
  Object.fromEntries(ZONES.map(z => [z.id, z])));

// Ref-only in docs/NEW_ASSETS.md: spawn nothing until modeled.
export const REF_ONLY = Object.freeze([
  'auto-parts-store', 'bluebird-fuel-and-mart', 'broken-span-bridge',
  'casa-rosita', 'cemetery-gate', 'corner-pocket-billiards',
  'creekbank-winery', 'farmhouse', 'hearthstone-pizza', 'hometown-fuel',
  'north-gate-checkpoint', 'route-72-grill', 'shoals-family-dental',
  'sports-complex-fieldhouse', 'town-hall',
]);

// Same coarse zone frame as the Layout A corridor placements, so the two
// layers agree on which zone a point belongs to. Scene metres.
export function zoneFor(x, y) {
  if (x > 3800) return 'lake-shallows';
  if (y > -1200 && y <= 0 && x < 1800) return 'homestead';
  if (y > 0) return 'north-woods';
  if (y > -2100) return 'farm-belt';
  return 'strip-downtown';
}

const finite = v => typeof v === 'number' && Number.isFinite(v);
const anchorOk = a => Array.isArray(a) && a.length === 2 && finite(a[0]) && finite(a[1]);

function distToSegment(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const len2 = dx * dx + dy * dy;
  const t = len2 ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len2)) : 0;
  return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
}

// Sanitizer rejects, never throws. modeledIds (from models/manifest.json)
// is optional; when given, anything not modeled is rejected too.
export function sanitizeScatter(doc, modeledIds = null) {
  const placements = [], rejected = [];
  const reject = (id, reason) => rejected.push({ id: id || null, reason });
  if (!doc || typeof doc !== 'object') {
    reject(null, 'not-an-object');
    return { placements, rejected, counts: {} };
  }
  if (doc.frame && !String(doc.frame).includes('scene metres')) {
    reject(null, 'wrong-frame');
    return { placements, rejected, counts: {} };
  }
  const modeled = modeledIds ? new Set(modeledIds) : null;
  const seen = new Set();
  const counts = {};
  for (const p of Array.isArray(doc.placements) ? doc.placements : []) {
    const id = p && typeof p.id === 'string' ? p.id : null;
    if (!id || !anchorOk(p.anchor)) { reject(id, 'bad-anchor'); continue; }
    if (seen.has(id)) { reject(id, 'duplicate'); continue; }
    const zone = ZONE_BY_ID[p.zone];
    if (!zone) { reject(id, 'unknown-zone'); continue; }
    if (zoneFor(p.anchor[0], p.anchor[1]) !== p.zone) {
      reject(id, 'zone-mismatch'); continue;
    }
    if (typeof p.modelId !== 'string' || REF_ONLY.includes(p.modelId)) {
      reject(id, 'ref-only'); continue;
    }
    if (modeled && !modeled.has(p.modelId)) { reject(id, 'not-modeled'); continue; }
    if (!zone.pool.some(([m]) => m === p.modelId)) {
      reject(id, 'not-in-zone-pool'); continue;
    }
    if (!finite(p.yaw_deg)) { reject(id, 'bad-yaw'); continue; }
    if (KEEP_CLEAR.some(k => Math.hypot(p.anchor[0] - k.x, p.anchor[1] - k.y) < k.clearM)) {
      reject(id, 'keep-clear'); continue;
    }
    // Day-1 guided route 1295 -> 1205 stays unblocked.
    if (distToSegment(p.anchor[0], p.anchor[1],
        SPAWN_1295.x, SPAWN_1295.y, HOME_1205.x, HOME_1205.y) < 15) {
      reject(id, 'guided-route'); continue;
    }
    if ((counts[p.zone] || 0) >= zone.cap) { reject(id, 'zone-cap'); continue; }
    seen.add(id);
    counts[p.zone] = (counts[p.zone] || 0) + 1;
    placements.push(p);
  }
  return { placements, rejected, counts };
}

export function densityReport(placements) {
  const counts = {};
  for (const p of placements || []) counts[p.zone] = (counts[p.zone] || 0) + 1;
  return ZONES.map(z => ({
    zone: z.id, count: counts[z.id] || 0, cap: z.cap,
    propSpacingM: z.propSpacingM, cluster: z.cluster,
    fill: z.cap ? Math.round(100 * (counts[z.id] || 0) / z.cap) / 100 : 0,
  }));
}

// Nearest placements to a point, capped: the active set for the consumer.
export function nearestPlacements(placements, x, y,
    radiusM = ACTIVE_RADIUS_M, cap = ACTIVE_CAP) {
  return (placements || [])
    .map(p => ({ p, d: Math.hypot(p.anchor[0] - x, p.anchor[1] - y) }))
    .filter(r => r.d <= radiusM)
    .sort((a, b) => a.d - b.d || (a.p.id < b.p.id ? -1 : 1))
    .slice(0, cap)
    .map(r => r.p);
}

export function createZoneScatterConsumer({
  scene, groundAuthority = null, groundHeight = null, data,
  modelPack = null, modeledIds = null,
  radiusM = ACTIVE_RADIUS_M, cap = ACTIVE_CAP,
} = {}) {
  const { placements, rejected, counts } = sanitizeScatter(data, modeledIds);
  const height = groundAuthority && typeof groundAuthority.height === 'function'
    ? (x, y) => groundAuthority.height(x, y)
    : typeof groundHeight === 'function' ? groundHeight : () => 0;
  const group = new THREE.Group();
  group.name = 'zone-scatter';
  if (scene) scene.add(group);
  const active = new Map(); // placement id -> cloned Object3D
  let visible = true;
  let lastCheck = null;
  const ensuredIds = new Set();

  // Load only the models the active set actually needs. Ensuring every
  // scatter model on first update preloaded all 15 GLBs (2.3 MB, ~28 MB
  // of texture if uploaded) for a 24-prop phone cap; ids stream in as
  // the player reaches zones that use them, then a forced recheck spawns.
  function ensureModels(want) {
    if (!modelPack || typeof modelPack.ensure !== 'function') return;
    const ids = [...new Set([...want.values()].map(p => p.modelId))]
      .filter(id => !ensuredIds.has(id));
    if (!ids.length) return;
    for (const id of ids) ensuredIds.add(id);
    Promise.resolve(modelPack.ensure(ids))
      .then(() => { lastCheck = null; })
      .catch(() => {});
  }

  function disposeClone(obj) {
    if (!obj) return;
    obj.traverse(o => {
      if (o.isMesh && o.geometry) {
        try { o.geometry.dispose(); } catch (e) { /* already released */ }
      }
    });
  }

  function spawn(p) {
    const tpl = modelPack && typeof modelPack.peek === 'function'
      ? modelPack.peek(p.modelId) : null;
    if (!tpl || typeof tpl.clone !== 'function') return false; // new asset or nothing
    const obj = collapseStaticClone(tpl.clone(true), { castShadow: false, receiveShadow: true });
    obj.position.set(p.anchor[0], height(p.anchor[0], p.anchor[1]), -p.anchor[1]);
    obj.rotation.set(0, (p.yaw_deg || 0) * Math.PI / 180, 0);
    obj.name = 'zone-scatter:' + p.id;
    obj.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = false;
      o.receiveShadow = true;
      o.matrixAutoUpdate = false;
      o.updateMatrix();
    });
    group.add(obj);
    active.set(p.id, obj);
    return true;
  }

  // Throttled by distance moved; safe to call every frame.
  function update(player) {
    if (!visible || !player || !finite(player.x) || !finite(player.y)) return active.size;
    if (lastCheck && Math.hypot(player.x - lastCheck.x, player.y - lastCheck.y) < 20) {
      return active.size;
    }
    lastCheck = { x: player.x, y: player.y };
    const want = new Map(
      nearestPlacements(placements, player.x, player.y, radiusM, cap).map(p => [p.id, p]));
    ensureModels(want);
    for (const [id, obj] of [...active]) {
      if (!want.has(id)) { group.remove(obj); disposeClone(obj); active.delete(id); }
    }
    for (const p of want.values()) if (!active.has(p.id)) spawn(p);
    return active.size;
  }

  function reseat() {
    for (const [id, obj] of active) {
      const p = placements.find(q => q.id === id);
      if (p) obj.position.y = height(p.anchor[0], p.anchor[1]);
    }
  }

  return {
    group, placements, rejected, counts,
    density: densityReport(placements),
    update, reseat,
    setVisible(v) { visible = !!v; group.visible = visible; },
    get visible() { return visible; },
    debug() {
      return { total: placements.length, rejected: rejected.length,
               active: active.size, counts, density: densityReport(placements) };
    },
    dispose() {
      for (const obj of active.values()) {
        group.remove(obj);
        disposeClone(obj);
      }
      active.clear();
      if (scene) scene.remove(group);
    },
  };
}
