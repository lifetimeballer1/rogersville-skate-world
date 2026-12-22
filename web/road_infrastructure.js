// Wave 6 Street Infrastructure (v2 Bob + Blender Ink-and-Watercolor GLBs).
//
// Lazily loads the 8 lightweight road-* GLBs after boot (never part of the
// phone boot gate) and places them deterministically along Rogersville's
// roads: wooden utility poles, gooseneck streetlights, highway W-beam
// guardrails, STOP signs, Speed Limit 35 signs, cast-iron red fire hydrants,
// rural mailboxes, and street-side concrete skate ledges.
//
// Mobile-safe contract (iPhone 14+):
// - Zero boot-gate impact (async lazy load after tap-to-start / world init).
// - Strict per-quality-tier instance caps (Q0 phone / Q1 mid / Q2 desktop).
// - Frustum-culled, castShadow off on phone, zero per-frame allocations.

import * as THREE from './three.module.js';
import { MODEL_IDS } from './model_pack.js';

export const ROAD_INFRA_IDS = Object.freeze([
  MODEL_IDS.road.utilityPole,
  MODEL_IDS.road.streetlight,
  MODEL_IDS.road.guardrail,
  MODEL_IDS.road.stopSign,
  MODEL_IDS.road.speedSign,
  MODEL_IDS.road.fireHydrant,
  MODEL_IDS.road.mailbox,
  MODEL_IDS.road.skateLedge,
]);

const ROAD_WIDTH = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5,
  residential: 6.5, living_street: 5, service: 4, unclassified: 6,
  track: 3.5, path: 2.5, footway: 2,
};

// Strict mobile-first caps per quality tier [Q0 phone, Q1 mid, Q2 desktop]
const TIER_CAPS = {
  utilityPole: [14, 24, 38],
  streetlight: [12, 22, 34],
  guardrail:   [10, 18, 28],
  stopSign:    [8,  14, 20],
  speedSign:   [6,  10, 16],
  fireHydrant: [8,  14, 22],
  mailbox:     [12, 20, 32],
  skateLedge:  [4,  7,  10],
};

function mulberry32(seed) {
  let a = seed >>> 0;
  return function random() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function roadWidth(r) {
  return ROAD_WIDTH[r && r.highway] || 6.5;
}

// Deterministic placement planner (pure JS, headless-testable without WebGL).
export function planRoadInfrastructure(town, opts = {}) {
  const roads = (town && town.roads) || [];
  const spawn = opts.spawn || [26, -630];
  const downtown = opts.downtown || (town && town.spawn
    ? [town.spawn.x, town.spawn.y] : null);
  const origins = [spawn];
  if (Array.isArray(downtown) && downtown.length >= 2
      && Math.hypot(downtown[0] - spawn[0], downtown[1] - spawn[1]) > 50) {
    origins.push(downtown);
  }
  const maxDist = opts.maxDist || 750;
  const rng = mulberry32(opts.seed || 0x52535736);
  const clearOfBuildings = typeof opts.clearOfBuildings === 'function'
    ? opts.clearOfBuildings
    : () => true;
  const nearOrigin = (x, y) => origins.some(o => Math.hypot(x - o[0], y - o[1]) <= maxDist);
  const roadDist = (r) => {
    const pts = r && r.pts;
    if (!pts || !pts.length) return Infinity;
    let best = Infinity;
    for (const p of pts) {
      for (const o of origins) best = Math.min(best, Math.hypot(p[0] - o[0], p[1] - o[1]));
    }
    return best;
  };
  const orderedRoads = roads.slice().sort((a, b) => roadDist(a) - roadDist(b));

  const plans = {
    utilityPole: [],
    streetlight: [],
    guardrail: [],
    stopSign: [],
    speedSign: [],
    fireHydrant: [],
    mailbox: [],
    skateLedge: [],
  };
  const occupied = [];
  const canPlace = (x, y, minSep, bldgPad) => {
    if (!nearOrigin(x, y)) return false;
    if (!clearOfBuildings(x, y, bldgPad)) return false;
    for (let i = 0; i < occupied.length; i++) {
      const o = occupied[i];
      if (Math.hypot(x - o[0], y - o[1]) < minSep) return false;
    }
    return true;
  };
  const claim = (list, x, y, yaw, minSep = 2.5) => {
    occupied.push([x, y, minSep]);
    list.push({ x, y, yaw });
  };

  for (let ri = 0; ri < orderedRoads.length; ri++) {
    const r = orderedRoads[ri];
    const pts = r && r.pts;
    if (!pts || pts.length < 2) continue;
    const hw = String(r.highway || '').toLowerCase();
    if (hw === 'service' || hw === 'track' || hw === 'path' || hw === 'footway') continue;
    const w = roadWidth(r);
    const half = w / 2;
    const isHighway = hw === 'primary' || hw === 'secondary' || hw === 'trunk' || w >= 9;
    const isRes = hw === 'residential' || hw === 'tertiary' || hw === 'unclassified';

    let accum = 0;
    let nextPole = 14 + rng() * 12;
    let nextLamp = 18 + rng() * 14;
    let nextMailbox = 16 + rng() * 18;
    let nextHydrant = 28 + rng() * 30;
    let nextGuard = 22 + rng() * 18;
    let nextSpeed = 40 + rng() * 35;

    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const dx = b[0] - a[0], dy = b[1] - a[1];
      const segLen = Math.hypot(dx, dy);
      if (segLen < 1.5) continue;
      const ux = dx / segLen, uy = dy / segLen;
      const nx = -uy, ny = ux;
      const roadYaw = Math.atan2(ux, -uy);

      // STOP sign near the start of side streets meeting larger roads
      if (i === 0 && isRes && plans.stopSign.length < TIER_CAPS.stopSign[2]) {
        const sx = a[0] + ux * 4.5 + nx * (half + 1.35);
        const sy = a[1] + uy * 4.5 + ny * (half + 1.35);
        if (canPlace(sx, sy, 4.0, 1.4)) {
          claim(plans.stopSign, sx, sy, roadYaw + Math.PI, 2.0);
        }
      }

      for (let d = 0; d < segLen; d += 4) {
        const s = accum + d;
        const px = a[0] + ux * d;
        const py = a[1] + uy * d;
        if (!nearOrigin(px, py)) continue;

        // Utility poles along one side of rural & residential roads
        if (s >= nextPole && plans.utilityPole.length < TIER_CAPS.utilityPole[2]) {
          const x = px + nx * (half + 3.2);
          const y = py + ny * (half + 3.2);
          if (canPlace(x, y, 4.0, 2.0)) {
            claim(plans.utilityPole, x, y, roadYaw, 3.0);
            nextPole = s + 34 + rng() * 14;
          }
        }

        // Gooseneck streetlights along highways & main town streets
        if (s >= nextLamp && (isHighway || w >= 7) && plans.streetlight.length < TIER_CAPS.streetlight[2]) {
          const side = (plans.streetlight.length % 2 === 0) ? 1 : -1;
          const x = px + nx * (half + 2.3) * side;
          const y = py + ny * (half + 2.3) * side;
          // Local +X arm points toward the road centreline
          const yaw = Math.atan2(-(ny * side), -(nx * side));
          if (canPlace(x, y, 4.0, 1.8)) {
            claim(plans.streetlight, x, y, yaw, 2.5);
            nextLamp = s + 30 + rng() * 12;
          }
        }

        // Highway steel W-beam guardrails along wider corridors
        if (s >= nextGuard && isHighway && plans.guardrail.length < TIER_CAPS.guardrail[2]) {
          const side = rng() < 0.5 ? 1 : -1;
          const x = px + nx * (half + 1.35) * side;
          const y = py + ny * (half + 1.35) * side;
          const yaw = Math.atan2(uy, ux) + (side < 0 ? Math.PI : 0);
          if (canPlace(x, y, 5.0, 2.6)) {
            claim(plans.guardrail, x, y, yaw, 4.2);
            nextGuard = s + 44 + rng() * 26;
          }
        }

        // Speed Limit 35 signs on main roads
        if (s >= nextSpeed && (isHighway || w >= 7) && plans.speedSign.length < TIER_CAPS.speedSign[2]) {
          const x = px + nx * (half + 1.55);
          const y = py + ny * (half + 1.55);
          if (canPlace(x, y, 4.5, 1.4)) {
            claim(plans.speedSign, x, y, roadYaw + Math.PI, 2.0);
            nextSpeed = s + 75 + rng() * 45;
          }
        }

        // Rural mailboxes on residential streets
        if (s >= nextMailbox && isRes && plans.mailbox.length < TIER_CAPS.mailbox[2]) {
          const side = rng() < 0.5 ? 1 : -1;
          const x = px + nx * (half + 1.55) * side;
          const y = py + ny * (half + 1.55) * side;
          const yaw = Math.atan2(-(ny * side), -(nx * side)) + Math.PI / 2;
          if (canPlace(x, y, 3.5, 1.4)) {
            claim(plans.mailbox, x, y, yaw, 1.8);
            nextMailbox = s + 26 + rng() * 20;
          }
        }

        // Classic red fire hydrants along town streets
        if (s >= nextHydrant && plans.fireHydrant.length < TIER_CAPS.fireHydrant[2]) {
          const side = (plans.fireHydrant.length % 2 === 0) ? -1 : 1;
          const x = px + nx * (half + 1.55) * side;
          const y = py + ny * (half + 1.55) * side;
          const yaw = Math.atan2(-(ny * side), -(nx * side));
          if (canPlace(x, y, 3.5, 1.4)) {
            claim(plans.fireHydrant, x, y, yaw, 1.8);
            nextHydrant = s + 58 + rng() * 34;
          }
        }

        // Street-side concrete skate ledges + grind rails near spawn & downtown
        if (plans.skateLedge.length < TIER_CAPS.skateLedge[2]
            && Math.hypot(px - spawn[0], py - spawn[1]) < 420
            && rng() < 0.03) {
          const side = rng() < 0.5 ? 1 : -1;
          const x = px + nx * (half + 3.6) * side;
          const y = py + ny * (half + 3.6) * side;
          const yaw = Math.atan2(uy, ux);
          if (canPlace(x, y, 6.0, 3.6)) {
            claim(plans.skateLedge, x, y, yaw, 4.8);
          }
        }
      }
      accum += segLen;
    }
  }
  return plans;
}

export function createRoadInfrastructure({
  scene,
  town,
  modelPack,
  groundHeight,
  clearOfBuildings,
  groundAuthority = null,
  quality = 1,
  spawn = [26, -630],
  downtown = null,
  isMobile = false,
} = {}) {
  const group = new THREE.Group();
  group.name = 'road-infrastructure-v2';
  if (scene) scene.add(group);

  let currentQuality = Math.max(0, Math.min(2, Math.floor(quality)));
  let disposed = false;
  const plans = planRoadInfrastructure(town, { spawn, downtown, clearOfBuildings });
  const mountedByKind = new Map();
  const loadedKinds = new Set();

  const safeY = (x, y) => {
    const h = typeof groundHeight === 'function' ? groundHeight(x, y) : 0;
    return Number.isFinite(h) ? h : 0;
  };

  function applyQualityVisibility() {
    for (const [kind, nodes] of mountedByKind.entries()) {
      const cap = (TIER_CAPS[kind] && TIER_CAPS[kind][currentQuality]) || 0;
      for (let i = 0; i < nodes.length; i++) {
        nodes[i].visible = i < cap;
      }
    }
  }

  function reseat() {
    if (disposed) return;
    for (const [kind, nodes] of mountedByKind.entries()) {
      const list = plans[kind] || [];
      for (let i = 0; i < nodes.length && i < list.length; i++) {
        const p = list[i];
        nodes[i].position.set(p.x, safeY(p.x, p.y), -p.y);
      }
    }
  }

  function mountKind(kind, modelId, gltf) {
    if (disposed || !gltf || !gltf.scene) return;
    const list = plans[kind] || [];
    const maxCap = (TIER_CAPS[kind] && TIER_CAPS[kind][2]) || list.length;
    const count = Math.min(list.length, maxCap);
    const nodes = [];
    for (let i = 0; i < count; i++) {
      const p = list[i];
      const clone = gltf.scene.clone(true);
      clone.position.set(p.x, safeY(p.x, p.y), -p.y);
      clone.rotation.set(0, p.yaw, 0);
      clone.traverse((o) => {
        if (o.isMesh) {
          o.frustumCulled = true;
          o.castShadow = !isMobile && currentQuality >= 2;
          o.receiveShadow = true;
        }
      });
      group.add(clone);
      nodes.push(clone);
    }
    mountedByKind.set(kind, nodes);
    loadedKinds.add(modelId);
    applyQualityVisibility();
  }

  // Lazy-load after boot without blocking the ready gate
  const entries = [
    ['utilityPole', MODEL_IDS.road.utilityPole],
    ['streetlight', MODEL_IDS.road.streetlight],
    ['guardrail',   MODEL_IDS.road.guardrail],
    ['stopSign',    MODEL_IDS.road.stopSign],
    ['speedSign',   MODEL_IDS.road.speedSign],
    ['fireHydrant', MODEL_IDS.road.fireHydrant],
    ['mailbox',     MODEL_IDS.road.mailbox],
    ['skateLedge',  MODEL_IDS.road.skateLedge],
  ];

  if (modelPack && typeof modelPack.load === 'function') {
    for (const [kind, id] of entries) {
      if (!(plans[kind] && plans[kind].length)) continue;
      Promise.resolve(modelPack.load(id))
        .then((gltf) => mountKind(kind, id, gltf))
        .catch(() => { /* optional dressing: never fail boot */ });
    }
  }

  const unregister = groundAuthority && typeof groundAuthority.register === 'function'
    ? groundAuthority.register(() => reseat()) : null;

  return {
    group,
    plans,
    reseat,
    setQuality(level) {
      currentQuality = Math.max(0, Math.min(2, Math.floor(level)));
      applyQualityVisibility();
    },
    dispose() {
      disposed = true;
      if (unregister) unregister();
      if (group.parent) group.parent.remove(group);
      mountedByKind.clear();
    },
    debug() {
      const counts = {};
      for (const [k, v] of Object.entries(plans)) counts[k] = v.length;
      return {
        quality: currentQuality,
        loaded: [...loadedKinds],
        planned: counts,
      };
    },
  };
}
