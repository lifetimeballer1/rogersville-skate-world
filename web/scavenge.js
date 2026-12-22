// Scavenging for the Rogersville survival start.
//
// Two jobs, both self-contained:
//   planRouteNodes()  - legacy 10-node route planner kept for compatibility.
//   createScavenge()  - draw typed loot places (or legacy nodes), run the
//                       one-tap search ring and route rolls through the seeded
//                       director. Seeded PRNG only in this module.
//
// No DOM, no game state, no save storage: the caller passes the scene, the
// ground sampler and the nodes/places, and reads back a plain inventory.
// Coordinates are (x, y) metres, +y north; three.js uses (x, z, -y).

import * as THREE from 'three';
import { collapseStaticClone } from './static_batch.js';
import { rollLoot } from './loot_places.js';
import { LOOT_KINDS as SHARED_LOOT_KINDS, RARITY_LABEL, LEGACY_RESOURCE_ALIASES } from './ids.js';
import { streamRng } from './prng.js';
import { searchSecondsFor } from './loot_director.js';
import { itemsWeight, itemsTotal } from './storage_system.js';
import { searchReachFor } from './loot_interiors.js';
import { rollThemedLoot, maybeLockpick } from './interior_containers.js';
import { hash32, makeRng } from './prng.js';
import { START_1295 } from './start_route.js';

export const LOOT_KINDS = [...SHARED_LOOT_KINDS];

const KIND_LABEL = {
  crate: 'crate',
  fridge: 'fridge',
  toolbox: 'toolbox',
  duffel: 'duffel',
  fuelcan: 'fuel can',
  container: 'container',
  house: 'house cache',
  store: 'store cache',
  shed: 'shed cache',
  wreck: 'wreck',
};

// [width, height, depth] per visual kind, in metres. Fuel can is a cylinder.
const KIND_SIZE = {
  crate: [0.78, 0.56, 0.62],
  fridge: [0.72, 1.52, 0.66],
  toolbox: [0.56, 0.30, 0.34],
  duffel: [0.72, 0.36, 0.36],
  fuelcan: [0.28, 0.56, 0.28],
};

const KIND_COLOUR = {
  crate: 0x9a7648,
  fridge: 0xc9ccc4,
  toolbox: 0x8c3f32,
  duffel: 0x4f5c3f,
  fuelcan: 0xb04a2e,
};

// Canonical haul keys. scrap/meds are accepted only when loading old saves.
const INVENTORY_KEYS = ['wood', 'metal', 'cloth', 'parts', 'food', 'water', 'fuel', 'junk'];
const SEARCH_SECONDS = 0.4; // base: one tap, 0.4 s ring
const SURFACE_LIFT_M = 0.06; // above ground and above the road ribbon (+0.02)
const NODE_REACH_M = 6;
const SEARCH_KEEP_M = 14;
const PROMPT_REACH_M = 9.0;
const EARLY_LOCKPICK_RANGE_M = 220;

// Route-stop marker treatment (2026-12-19): the 11 pinned travel beats on
// the 1295 -> Strip drive (ids route-stop-*) get a diegetic roadside marker
// so they read at skating/driving distance instead of a low toolbox lost in
// grass: a weathered leaning post, a faded-orange reflector plate crossed
// at its top (readable from any approach angle), and a worn dirt patch
// where the grass is trampled flat. Their existing amber beacon instance
// is also scaled up. No new models, textures or lights: three instanced
// meshes total (posts / plates / patches), ~600 triangles for all 11 stops.
// Guard-tested in tests/js/route_stop_markers_test.mjs.
export const ROUTE_STOP_MARKER = Object.freeze({
  postHeightM: 2.3,
  postOffsetM: 0.9, // beside the loot prop, never through it
  plateWidthM: 0.56,
  plateHeightM: 0.38,
  plateCentreM: 2.02,
  patchRadiusM: 1.5,
  beaconBeamScaleXZ: 1.9,
  beaconBeamScaleY: 1.15,
  beaconDiamondScale: 1.5,
  drawCalls: 3,
  maxTriangles: 700,
});

// ------------------------------------------------------------ small maths --

function pointSegDist(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const l2 = dx * dx + dy * dy || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l2));
  const qx = ax + dx * t, qy = ay + dy * t;
  return { d: Math.hypot(px - qx, py - qy), t, qx, qy };
}

function segSegDist(a, b, c, d) {
  const cross = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]);
  const d1 = cross(c, d, a), d2 = cross(c, d, b);
  const d3 = cross(a, b, c), d4 = cross(a, b, d);
  if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
      ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) return 0;
  return Math.min(
    pointSegDist(a[0], a[1], c[0], c[1], d[0], d[1]).d,
    pointSegDist(b[0], b[1], c[0], c[1], d[0], d[1]).d,
    pointSegDist(c[0], c[1], a[0], a[1], b[0], b[1]).d,
    pointSegDist(d[0], d[1], a[0], a[1], b[0], b[1]).d,
  );
}

function polyRouteDistance(poly, a, b) {
  let best = Infinity;
  for (let i = 0; i < poly.length; i++) {
    const p = poly[i];
    best = Math.min(best, pointSegDist(p[0], p[1], a[0], a[1], b[0], b[1]).d);
    const q = poly[(i + 1) % poly.length];
    best = Math.min(best, segSegDist(p, q, a, b));
  }
  return best;
}

function nearestOnPoly(poly, x, y) {
  let best = null;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const r = pointSegDist(x, y, a[0], a[1], b[0], b[1]);
    if (!best || r.d < best.d) best = { x: r.qx, y: r.qy, d: r.d };
  }
  return best;
}

function centroid(poly) {
  let x = 0, y = 0;
  for (const p of poly) { x += p[0]; y += p[1]; }
  return [x / poly.length, y / poly.length];
}

function pointInPoly(x, y, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], yi = poly[i][1];
    const xj = poly[j][0], yj = poly[j][1];
    if (((yi > y) !== (yj > y)) &&
        (x < (xj - xi) * (y - yi) / (yj - yi || 1e-9) + xi)) inside = !inside;
  }
  return inside;
}

function wrappingText(keys, i) {
  return keys[i % keys.length];
}

// -------------------------------------------------------------- planning ---

/**
 * Legacy route planner kept for compatibility and old tests. New loot uses
 * planLootPlaces() in web/loot_director.js.
 */
export function planRouteNodes(options = {}) {
  const { buildings, roads, from, to, max = 10, spacing = 35 } = options || {};
  if (!Array.isArray(from) || !Array.isArray(to)) return [];
  const a = [Number(from[0]), Number(from[1])];
  const b = [Number(to[0]), Number(to[1])];
  if (![...a, ...b].every(Number.isFinite)) return [];
  const gap = Number.isFinite(spacing) && spacing > 0 ? spacing : 35;
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const segLen = Math.hypot(dx, dy) || 1e-9;
  const ux = dx / segLen, uy = dy / segLen;
  const limit = Math.max(0, Math.min(30, max | 0));
  if (!limit) return [];

  const roadSegs = [];
  for (const road of Array.isArray(roads) ? roads : []) {
    const pts = road && Array.isArray(road.pts) ? road.pts : null;
    if (!pts || pts.length < 2) continue;
    for (let i = 0; i < pts.length - 1; i++) {
      const p = pts[i], q = pts[i + 1];
      if (!Array.isArray(p) || !Array.isArray(q)) continue;
      const ax = Number(p[0]), ay = Number(p[1]);
      const bx = Number(q[0]), by = Number(q[1]);
      if (![ax, ay, bx, by].every(Number.isFinite)) continue;
      if (segSegDist([ax, ay], [bx, by], a, b) > 30) continue;
      roadSegs.push({ ax, ay, bx, by });
    }
  }
  if (roadSegs.length) {
    const roadOut = [];
    const side = [1, -1];
    let k = 0;
    for (let along = Math.min(gap, segLen * 0.2); along < segLen * 0.9 && roadOut.length < limit; along += gap) {
      const px = a[0] + ux * along, py = a[1] + uy * along;
      let best = null;
      for (const s of roadSegs) {
        const r = pointSegDist(px, py, s.ax, s.ay, s.bx, s.by);
        if (!best || r.d < best.d) best = { d: r.d, qx: r.qx, qy: r.qy, s };
      }
      if (!best || best.d > 25) continue;
      const s = best.s;
      const rdx = s.bx - s.ax, rdy = s.by - s.ay;
      const rlen = Math.hypot(rdx, rdy) || 1e-9;
      const off = 2.0 * side[k % 2];
      const x = best.qx + (-rdy / rlen) * off;
      const y = best.qy + (rdx / rlen) * off;
      if (roadOut.some(p => Math.hypot(p.x - x, p.y - y) < gap * 0.6)) continue;
      let inside = false;
      for (const poly of Array.isArray(buildings) ? buildings : []) {
        if (Array.isArray(poly) && poly.length >= 3 && pointInPoly(x, y, poly)) { inside = true; break; }
      }
      if (inside) continue;
      roadOut.push({ x, y });
      k += 1;
    }
    if (roadOut.length) {
      return roadOut.slice(0, limit).map((p, i) => ({
        x: Number(p.x.toFixed(2)),
        y: Number(p.y.toFixed(2)),
        kind: wrappingText(LOOT_KINDS, i),
      }));
    }
  }

  const candidates = [];
  for (const poly of Array.isArray(buildings) ? buildings : []) {
    if (!Array.isArray(poly) || poly.length < 3) continue;
    const dist = polyRouteDistance(poly, a, b);
    if (dist > 35) continue;
    const c = centroid(poly);
    const t = Math.max(0, Math.min(1, ((c[0] - a[0]) * ux + (c[1] - a[1]) * uy) / segLen));
    const roadX = a[0] + ux * t * segLen, roadY = a[1] + uy * t * segLen;
    const wall = nearestOnPoly(poly, roadX, roadY);
    if (!wall) continue;
    const away = Math.hypot(roadX - wall.x, roadY - wall.y) || 1e-9;
    if (away - 6 < 8.5) continue;
    candidates.push({ t, x: wall.x + (roadX - wall.x) / away * 6, y: wall.y + (roadY - wall.y) / away * 6 });
  }

  candidates.sort((p, q) => p.t - q.t);
  const out = [];
  let lastAlong = -Infinity;
  for (const c of candidates) {
    if (out.length >= limit) break;
    const along = c.t * segLen;
    if (along - lastAlong < gap) continue;
    out.push({ x: c.x, y: c.y });
    lastAlong = along;
  }

  if (out.length < limit) {
    const side = [1, -1];
    let k = 0;
    for (let along = Math.min(gap, segLen * 0.2); along < segLen * 0.9 && out.length < limit; along += gap) {
      const px = a[0] + ux * along;
      const py = a[1] + uy * along;
      const x = px - uy * 9.5 * side[k % 2];
      const y = py + ux * 9.5 * side[k % 2];
      if (out.some(p => Math.hypot(p.x - x, p.y - y) < gap * 0.75)) continue;
      out.push({ x, y });
      k += 1;
    }
  }

  out.sort((p, q) => ((p.x - a[0]) * ux + (p.y - a[1]) * uy)
    - ((q.x - a[0]) * ux + (q.y - a[1]) * uy));

  return out.slice(0, limit).map((p, i) => ({
    x: Number(p.x.toFixed(2)),
    y: Number(p.y.toFixed(2)),
    kind: wrappingText(LOOT_KINDS, i),
  }));
}

// --------------------------------------------------------------- runtime ---

function emptyInventory() {
  const inv = {};
  for (const k of INVENTORY_KEYS) inv[k] = 0;
  return inv;
}

function visualKindFor(place, index) {
  if (!place) return wrappingText(LOOT_KINDS, index);
  if (LOOT_KINDS.includes(place.visualKind)) return place.visualKind;
  switch (place.kind) {
    case 'house': return 'fridge';
    case 'store': return 'toolbox';
    case 'shed': return index % 2 ? 'toolbox' : 'crate';
    case 'wreck': return 'fuelcan';
    case 'container': return index % 2 ? 'duffel' : 'crate';
    default: return wrappingText(LOOT_KINDS, index);
  }
}

export function createScavenge(options = {}) {
  const { scene, groundHeight, nodes, onPrompt } = options || {};
  if (!scene) throw new Error('createScavenge needs a scene');
  const heightAt = typeof groundHeight === 'function' ? groundHeight : () => 0;
  const surfaceLift = Number.isFinite(options.surfaceLift) ? Math.max(0, options.surfaceLift) : SURFACE_LIFT_M;
  const baseSearchSeconds = Number.isFinite(options.searchSeconds) && options.searchSeconds > 0
    ? options.searchSeconds : SEARCH_SECONDS;
  const director = options.director && typeof options.director.search === 'function' ? options.director : null;
  const onEvent = typeof options.onEvent === 'function' ? options.onEvent : null;
  const canReach = typeof options.canReach === 'function' ? options.canReach : null;
  const getDay = typeof options.getDay === 'function' ? options.getDay : () => (director && director.getDay ? director.getDay() : 1);
  const getFlow = typeof options.getFlow === 'function' ? options.getFlow : () => 1;
  const getNeeds = typeof options.getNeeds === 'function' ? options.getNeeds : () => null;
  const getKeys = typeof options.getKeys === 'function' ? options.getKeys : () => options.keys || [];
  const getWallet = typeof options.getWallet === 'function' ? options.getWallet : () => null;
  const getEntity = typeof options.getEntity === 'function' ? options.getEntity : () => undefined;
  const spawnPointFrom = (raw) => {
    if (Array.isArray(raw) && raw.length >= 2) {
      const x = Number(raw[0]), y = Number(raw[1]);
      if (Number.isFinite(x) && Number.isFinite(y)) return { x, y };
    } else if (raw && typeof raw === 'object') {
      const x = Number(raw.x), y = Number(raw.y);
      if (Number.isFinite(x) && Number.isFinite(y)) return { x, y };
    }
    return null;
  };
  const staticSpawn = spawnPointFrom(options.spawn);
  const getSpawn = typeof options.getSpawn === 'function' ? options.getSpawn : null;
  const spawnPoint = () => {
    if (getSpawn) {
      try {
        const p = spawnPointFrom(getSpawn());
        if (p) return p;
      } catch (e) { /* fall back to the static spawn */ }
    }
    return staticSpawn || { x: START_1295.x, y: START_1295.y };
  };
  // Storage wiring: lootGate(bundle, placeId) -> {added, leftover} caps what
  // enters the backpack; getLeftover(placeId) returns a prior leftover bundle
  // still sitting at that place (re-search collects it before any new roll).
  const lootGate = typeof options.lootGate === 'function' ? options.lootGate : null;
  const getLeftover = typeof options.getLeftover === 'function' ? options.getLeftover : null;
  const leftoverBundle = (placeId) => {
    if (!getLeftover) return null;
    try {
      const b = getLeftover(placeId);
      return b && itemsTotal(b) > 0 ? b : null;
    } catch (e) { return null; }
  };
  const seed = Number.isFinite(Number(options.seed)) ? (Number(options.seed) >>> 0) : 1;
  const legacyRng = options.rng || streamRng(seed, 'scavenge-legacy');

  const groundZ = (x, y) => {
    try {
      const z = heightAt(x, y);
      return Number.isFinite(z) ? z : 0;
    } catch (e) { return 0; }
  };
  const placeOffset = (node) => (node && node.access === 'roof' ? Math.max(0.5, Number(node.roofHeight) || 3.2) : 0);

  // Places come from the director/planner; legacy nodes keep the 10-node API.
  let placeSource = null;
  if (Array.isArray(options.places)) placeSource = options.places;
  else if (director && typeof director.listPlaces === 'function') placeSource = director.listPlaces();
  const usingPlaces = Array.isArray(placeSource);
  const list = [];

  if (usingPlaces) {
    placeSource.forEach((pl, i) => {
      if (!pl || typeof pl !== 'object') return;
      const x = Number(pl.x), y = Number(pl.y);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return;
      const placeId = typeof pl.id === 'string' && pl.id ? pl.id : 'place:' + i;
      let empty = pl.empty;
      if (empty === undefined && director && typeof director.isPlaceEmpty === 'function') {
        try { empty = director.isPlaceEmpty(placeId, getDay()); } catch (e) { empty = false; }
      }
      list.push({
        x, y,
        kind: visualKindFor(pl, i),
        placeKind: pl.kind || 'container',
        placeId,
        routeStop: placeId.startsWith('route-stop-'),
        placeLabel: pl.label || '',
        access: pl.access === 'roof' ? 'roof' : pl.access === 'interior' ? 'interior' : 'ground',
        roofHeight: Number.isFinite(Number(pl.roofHeight)) ? Number(pl.roofHeight) : 3.2,
        locked: pl.locked && pl.locked.keyId ? { ...pl.locked } : null,
        respawn: pl.respawn,
        refillDay: pl.refillDay !== undefined && pl.refillDay !== null ? Number(pl.refillDay) : null,
        index: i,
        empty: !!empty && !leftoverBundle(placeId),
        place: pl,
      });
    });
  } else {
    (Array.isArray(nodes) ? nodes : []).forEach((n, i) => {
      const x = Number(n && n.x), y = Number(n && n.y);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return;
      list.push({
        x, y,
        kind: n && LOOT_KINDS.includes(n.kind) ? n.kind : wrappingText(LOOT_KINDS, i),
        placeKind: null,
        placeId: 'node:' + i,
        routeStop: false,
        placeLabel: '',
        access: 'ground',
        roofHeight: 0,
        locked: null,
        respawn: undefined,
        refillDay: null,
        index: i,
        empty: false,
        place: null,
      });
    });
  }

  function emit(type, payload) {
    if (!onEvent) return;
    try { onEvent(type, payload); } catch (e) { /* audio/UI callback never breaks search */ }
  }

  const inv = emptyInventory();
  const group = new THREE.Group();
  group.name = 'scavenge-nodes';
  scene.add(group);

  const meshes = [];
  const byKind = new Map();
  for (const kind of LOOT_KINDS) byKind.set(kind, []);
  for (const n of list) byKind.get(n.kind).push(n);
  const modelTemplates = options.models || {};
  const modelNodes = new Map();
  const emptyModelMat = new THREE.MeshLambertMaterial({ color: 0x3b3d3c });

  const material = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: 0.82,
    metalness: 0.08,
    emissive: 0x15100a,
    emissiveIntensity: 0.35,
  });

  for (const kind of LOOT_KINDS) {
    const bucket = byKind.get(kind);
    if (!bucket.length) continue;
    const tpl = modelTemplates[kind];
    if (tpl && typeof tpl.clone === 'function') {
      for (const n of bucket) {
        const clone = collapseStaticClone(tpl.clone(true));
        const z = groundZ(n.x, n.y) + placeOffset(n);
        clone.position.set(n.x, z + surfaceLift, -n.y);
        clone.rotation.y = (n.index * 1.7) % (Math.PI * 2);
        clone.name = 'scavenge-model-' + kind + '-' + n.index;
        n._clone = clone;
        const meshesIn = [], matsIn = [];
        clone.traverse(o => {
          if (!o.isMesh) return;
          o.castShadow = true;
          o.receiveShadow = true;
          meshesIn.push(o);
          matsIn.push(o.material);
        });
        n._model = { meshes: meshesIn, mats: matsIn };
        modelNodes.set(n, n._model);
        group.add(clone);
      }
      continue;
    }
    const [w, h, d] = KIND_SIZE[kind];
    const geo = kind === 'fuelcan'
      ? new THREE.CylinderGeometry(w / 2, w / 2, h, 8)
      : new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.InstancedMesh(geo, material, bucket.length);
    mesh.name = 'scavenge-' + kind;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    const base = new THREE.Color(KIND_COLOUR[kind]);
    const dark = new THREE.Color(0x3b3d3c);
    const colour = new THREE.Color();
    const matrix = new THREE.Matrix4();
    bucket.forEach((n, i) => {
      const z = groundZ(n.x, n.y) + placeOffset(n);
      matrix.makeTranslation(n.x, z + h / 2 + surfaceLift, -n.y);
      mesh.setMatrixAt(i, matrix);
      colour.copy(n.empty ? dark : base);
      mesh.setColorAt(i, colour);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    group.add(mesh);
    meshes.push({ kind, mesh, bucket, base, dark, geo, h });
  }

  // Beacons: one amber beam and one floating diamond per node.
  const beaconBeamGeo = new THREE.CylinderGeometry(0.09, 0.09, 3.4, 6);
  const beaconBeamMat = new THREE.MeshBasicMaterial({
    color: 0xffbe46, transparent: true, opacity: 0.42,
    depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const beaconDiaGeo = new THREE.OctahedronGeometry(0.34, 0);
  const beaconDiaMat = new THREE.MeshBasicMaterial({ color: 0xffd27a });
  const beaconBeams = new THREE.InstancedMesh(beaconBeamGeo, beaconBeamMat, Math.max(1, list.length));
  const beaconDias = new THREE.InstancedMesh(beaconDiaGeo, beaconDiaMat, Math.max(1, list.length));
  beaconBeams.name = 'scavenge-beacon-beams';
  beaconDias.name = 'scavenge-beacon-diamonds';
  beaconBeams.count = list.length;
  beaconDias.count = list.length;
  beaconBeams.frustumCulled = false;
  beaconDias.frustumCulled = false;
  group.add(beaconBeams, beaconDias);
  const beaconMatrix = new THREE.Matrix4();
  const beaconPos = new THREE.Vector3();
  const beaconQuat = new THREE.Quaternion();
  const beaconScale = new THREE.Vector3();
  function setBeacon(node) {
    const i = list.indexOf(node);
    if (i < 0) return;
    if (node.empty || node.retired) {
      beaconMatrix.makeScale(0, 0, 0);
      beaconBeams.setMatrixAt(i, beaconMatrix);
      beaconDias.setMatrixAt(i, beaconMatrix);
    } else if (node.routeStop) {
      // Travel beats read from further off: same two instanced meshes, just
      // a wider/taller beam instance and a bigger diamond. Zero extra draws.
      const z = groundZ(node.x, node.y) + placeOffset(node);
      const beamH = 3.4 * ROUTE_STOP_MARKER.beaconBeamScaleY;
      beaconPos.set(node.x, z + beamH / 2, -node.y);
      beaconScale.set(ROUTE_STOP_MARKER.beaconBeamScaleXZ,
        ROUTE_STOP_MARKER.beaconBeamScaleY, ROUTE_STOP_MARKER.beaconBeamScaleXZ);
      beaconMatrix.compose(beaconPos, beaconQuat, beaconScale);
      beaconBeams.setMatrixAt(i, beaconMatrix);
      const dia = ROUTE_STOP_MARKER.beaconDiamondScale;
      beaconPos.set(node.x, z + beamH + 0.16 + 0.34 * dia, -node.y);
      beaconScale.set(dia, dia, dia);
      beaconMatrix.compose(beaconPos, beaconQuat, beaconScale);
      beaconDias.setMatrixAt(i, beaconMatrix);
    } else {
      const z = groundZ(node.x, node.y) + placeOffset(node);
      beaconMatrix.makeTranslation(node.x, z + 1.7, -node.y);
      beaconBeams.setMatrixAt(i, beaconMatrix);
      beaconMatrix.makeTranslation(node.x, z + 3.9, -node.y);
      beaconDias.setMatrixAt(i, beaconMatrix);
    }
    beaconBeams.instanceMatrix.needsUpdate = true;
    beaconDias.instanceMatrix.needsUpdate = true;
  }
  for (const n of list) setBeacon(n);
  beaconBeams.computeBoundingSphere();
  beaconDias.computeBoundingSphere();

  // Route-stop markers: one instanced mesh each for posts, crossed reflector
  // plates (two per stop, so a plate face reads from any approach) and worn
  // dirt patches. The post/plate/patch stay after searching (they are
  // physical); only the plate colour dims with the beacon. Deterministic
  // per-stop yaw/lean/colour from the list index, no RNG state consumed.
  const routeNodes = list.filter((n) => n.routeStop);
  const routeMarkerMeshes = [];
  let routePostMesh = null, routePlateMesh = null, routePatchMesh = null;
  const routePlateLive = new THREE.Color(0xd97c33); // faded safety orange
  const routePlatePale = new THREE.Color(0xe8b07a);
  const routePlateEmpty = new THREE.Color(0x5c554b);
  function paintRoutePlate(node) {
    if (!routePlateMesh) return;
    const k = routeNodes.indexOf(node);
    if (k < 0) return;
    const colour = new THREE.Color();
    if (node.empty) colour.copy(routePlateEmpty);
    else colour.copy(routePlateLive).lerp(routePlatePale, ((node.index * 37) % 10) / 18);
    routePlateMesh.setColorAt(k * 2, colour);
    routePlateMesh.setColorAt(k * 2 + 1, colour);
    if (routePlateMesh.instanceColor) routePlateMesh.instanceColor.needsUpdate = true;
  }
  function layoutRouteMarkers() {
    if (!routeNodes.length) return;
    const pos = new THREE.Vector3();
    const quat = new THREE.Quaternion();
    const euler = new THREE.Euler();
    const scale = new THREE.Vector3(1, 1, 1);
    const mat = new THREE.Matrix4();
    const up = new THREE.Vector3();
    routeNodes.forEach((node, k) => {
      const z = groundZ(node.x, node.y) + placeOffset(node);
      const yaw = node.index * 2.399963; // golden angle: no two alike
      const lean = 0.03 + ((node.index * 13) % 5) * 0.012; // settled, not fallen
      const px = node.x + Math.cos(yaw) * ROUTE_STOP_MARKER.postOffsetM;
      const py = node.y + Math.sin(yaw) * ROUTE_STOP_MARKER.postOffsetM;
      euler.set(Math.cos(yaw) * lean, yaw, Math.sin(yaw) * lean);
      quat.setFromEuler(euler);
      pos.set(px, z + ROUTE_STOP_MARKER.postHeightM / 2, -py);
      scale.set(1, 1, 1);
      mat.compose(pos, quat, scale);
      routePostMesh.setMatrixAt(k, mat);
      // Plates ride the leaning post axis at plateCentreM.
      up.set(0, 1, 0).applyQuaternion(quat);
      for (let f = 0; f < 2; f++) {
        const plateQuat = new THREE.Quaternion().setFromEuler(
          new THREE.Euler(0, f * Math.PI / 2, 0)).premultiply(quat);
        pos.set(px + up.x * (ROUTE_STOP_MARKER.plateCentreM - ROUTE_STOP_MARKER.postHeightM / 2),
          z + ROUTE_STOP_MARKER.postHeightM / 2
            + up.y * (ROUTE_STOP_MARKER.plateCentreM - ROUTE_STOP_MARKER.postHeightM / 2),
          -py + up.z * (ROUTE_STOP_MARKER.plateCentreM - ROUTE_STOP_MARKER.postHeightM / 2));
        mat.compose(pos, plateQuat, scale);
        routePlateMesh.setMatrixAt(k * 2 + f, mat);
      }
      // Worn patch under the prop: flat, slightly irregular ellipse.
      euler.set(-Math.PI / 2, 0, yaw);
      quat.setFromEuler(euler);
      pos.set(node.x, z + 0.035, -node.y);
      scale.set(1.12, 0.85, 1);
      mat.compose(pos, quat, scale);
      routePatchMesh.setMatrixAt(k, mat);
    });
    for (const mesh of routeMarkerMeshes) {
      mesh.instanceMatrix.needsUpdate = true;
      mesh.computeBoundingSphere();
    }
  }
  if (routeNodes.length) {
    const postGeo = new THREE.BoxGeometry(0.10, ROUTE_STOP_MARKER.postHeightM, 0.10);
    const postMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    routePostMesh = new THREE.InstancedMesh(postGeo, postMat, routeNodes.length);
    routePostMesh.name = 'route-stop-posts';
    const plateGeo = new THREE.BoxGeometry(ROUTE_STOP_MARKER.plateWidthM,
      ROUTE_STOP_MARKER.plateHeightM, 0.04);
    const plateMat = new THREE.MeshLambertMaterial({
      color: 0xffffff, emissive: 0x2a1406, // reflector catch, not a light source
    });
    routePlateMesh = new THREE.InstancedMesh(plateGeo, plateMat, routeNodes.length * 2);
    routePlateMesh.name = 'route-stop-plates';
    const patchGeo = new THREE.CircleGeometry(ROUTE_STOP_MARKER.patchRadiusM, 18);
    const patchMat = new THREE.MeshLambertMaterial({
      color: 0xffffff, polygonOffset: true, polygonOffsetFactor: -1,
    });
    routePatchMesh = new THREE.InstancedMesh(patchGeo, patchMat, routeNodes.length);
    routePatchMesh.name = 'route-stop-patches';
    const postDark = new THREE.Color(0x4a3a2a);
    const postGrey = new THREE.Color(0x6b6257);
    const patchDark = new THREE.Color(0x3d3428);
    const patchPale = new THREE.Color(0x5a4c38);
    const colour = new THREE.Color();
    routeNodes.forEach((node, k) => {
      colour.copy(postDark).lerp(postGrey, ((node.index * 29) % 10) / 14);
      routePostMesh.setColorAt(k, colour);
      colour.copy(patchDark).lerp(patchPale, ((node.index * 17) % 10) / 16);
      routePatchMesh.setColorAt(k, colour);
    });
    for (const mesh of [routePostMesh, routePlateMesh, routePatchMesh]) {
      // Instances span the whole drive; a shared bounding sphere would
      // never cull anyway, and a stale one could hide every marker.
      mesh.frustumCulled = false;
      mesh.castShadow = mesh !== routePatchMesh;
      mesh.receiveShadow = true;
      routeMarkerMeshes.push(mesh);
      group.add(mesh);
    }
    layoutRouteMarkers();
    for (const node of routeNodes) paintRoutePlate(node);
  }
  function routeMarkerCensus() {
    let triangles = 0;
    for (const mesh of routeMarkerMeshes) {
      const geo = mesh.geometry;
      const tris = geo.index ? geo.index.count / 3
        : geo.getAttribute('position').count / 3;
      triangles += tris * mesh.count;
    }
    return {
      stops: routeNodes.length,
      drawCalls: routeMarkerMeshes.length,
      triangles,
      postHeightM: ROUTE_STOP_MARKER.postHeightM,
      plateCentreM: ROUTE_STOP_MARKER.plateCentreM,
      patchRadiusM: ROUTE_STOP_MARKER.patchRadiusM,
    };
  }

  // Progress arc above the node being searched.
  const ringGeo = new THREE.RingGeometry(0.30, 0.40, 32);
  const ringMat = new THREE.MeshBasicMaterial({
    color: 0xffbe46, side: THREE.DoubleSide, transparent: true, opacity: 0.95,
    depthWrite: false, depthTest: false,
  });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.name = 'scavenge-progress';
  ring.rotation.x = -Math.PI / 2;
  ring.renderOrder = 999;
  ring.visible = false;
  group.add(ring);

  let active = null;
  let promptNode = null;
  let channel = 0;
  let lastPrompt = '';
  let ringNode = -1;
  let autoSearch = false;
  let pendingFound = null;
  let pendingError = null;
  let lastDirectorDay = getDay();

  function nodeTitle(node) {
    if (node.placeLabel) return node.placeLabel;
    if (node.placeKind && KIND_LABEL[node.placeKind]) return KIND_LABEL[node.placeKind];
    return KIND_LABEL[node.kind] || node.kind;
  }

  function promptTextFor(node) {
    if (!node) return null;
    const tail = node.locked && node.locked.keyId ? ' · needs key' : '';
    const where = node.access === 'roof' ? 'roof ' : node.access === 'interior' ? '' : '';
    if (node.place && node.place.label && /^(Open|Search|Check) /.test(node.place.label)) {
      return node.place.label + tail;
    }
    if (node.placeLabel && /^(Open|Search|Check) /.test(node.placeLabel)) {
      return node.placeLabel + tail;
    }
    const verb = node.access === 'interior' ? 'Search inside the ' : 'Search the ';
    return verb + where + nodeTitle(node) + tail;
  }

  function emitPrompt() {
    const text = promptTextFor(promptNode);
    if (text === lastPrompt) return;
    lastPrompt = text;
    if (typeof onPrompt === 'function') onPrompt(text);
  }

  function repaint(node) {
    setBeacon(node);
    if (node && node.routeStop) paintRoutePlate(node);
    const model = node && modelNodes.get(node);
    if (model) {
      model.meshes.forEach((mesh, i) => {
        mesh.material = node.empty ? emptyModelMat : model.mats[i];
      });
      return;
    }
    for (const entry of meshes) {
      const i = entry.bucket.indexOf(node);
      if (i < 0) continue;
      entry.mesh.setColorAt(i, node.empty ? entry.dark : entry.base);
      if (entry.mesh.instanceColor) entry.mesh.instanceColor.needsUpdate = true;
      return;
    }
  }

  function nodeReachable(node, player) {
    if (node.access === 'interior' || node.access === 'roof') {
      if (canReach) {
        try { return !!canReach(node.place || node, player); } catch (e) { return false; }
      }
      if (node.access === 'interior') return true;
      if (!player) return false;
      const pz = Number(player.z);
      if (!Number.isFinite(pz)) return false;
      return pz >= groundZ(node.x, node.y) + placeOffset(node) - 1.0;
    }
    return true;
  }

  function nearestNode(player, reach = NODE_REACH_M) {
    if (!player) return null;
    let best = null, bestD = reach;
    for (const n of list) {
      if (n.empty || n.retired) continue;
      if (!nodeReachable(n, player)) continue;
      const reachHere = Math.min(reach, searchReachFor(n, reach));
      const d = Math.hypot(n.x - player.x, n.y - player.y);
      if (d <= reachHere && d <= bestD) { bestD = d; best = n; }
    }
    return best;
  }

  function placeRing(node) {
    if (!node) { ring.visible = false; return; }
    const z = groundZ(node.x, node.y) + placeOffset(node);
    ring.position.set(node.x, z + surfaceLift + 1.95, -node.y);
    ring.visible = true;
  }

  function updateRing(progress01) {
    const segs = 32;
    const n = Math.max(0, Math.min(segs, Math.floor(progress01 * segs)));
    ringGeo.setDrawRange(0, n * 6);
    ring.visible = n > 0;
  }

  function effectiveSearchSeconds() {
    if (director) {
      let flow = 1;
      try { flow = getFlow(); } catch (e) { flow = 1; }
      return searchSecondsFor(flow);
    }
    return baseSearchSeconds;
  }

  function reseatPlaces(places) {
    const map = new Map();
    for (const p of Array.isArray(places) ? places : []) {
      if (p && typeof p.id === 'string') map.set(p.id, p);
    }
    const seen = new Set();
    for (const n of list) {
      const p = map.get(n.placeId);
      if (!p) {
        // Collision reseats rebuild interior extras; drop stale containers
        // so a leftover node cannot keep an old building index.
        n.retired = true;
        n.empty = true;
        if (n._clone) n._clone.visible = false;
        continue;
      }
      n.retired = false;
      if (n._clone) n._clone.visible = true;
      seen.add(n.placeId);
      if (Number.isFinite(Number(p.x))) n.x = Number(p.x);
      if (Number.isFinite(Number(p.y))) n.y = Number(p.y);
      if (p.access === 'roof' || p.access === 'interior' || p.access === 'ground') n.access = p.access;
      if (p.label) n.placeLabel = String(p.label);
      n.place = p;
    }
    for (const p of Array.isArray(places) ? places : []) {
      if (!p || typeof p.id !== 'string' || seen.has(p.id)) continue;
      const x = Number(p.x), y = Number(p.y);
      if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
      list.push({
        x, y,
        kind: visualKindFor(p, list.length),
        placeKind: p.kind || 'container',
        placeId: p.id,
        routeStop: false,
        placeLabel: p.label || '',
        access: p.access === 'interior' ? 'interior' : 'ground',
        roofHeight: 3.2,
        locked: null,
        respawn: p.respawn,
        refillDay: null,
        index: list.length,
        empty: false,
        place: p,
      });
    }
    refreshGround();
    return list.length;
  }

  function refreshGround() {
    for (const n of list) {
      if (n._clone) {
        n._clone.visible = !n.retired;
        n._clone.position.set(n.x, groundZ(n.x, n.y) + placeOffset(n) + surfaceLift, -n.y);
      }
    }
    const m = new THREE.Matrix4();
    for (const entry of meshes) {
      entry.bucket.forEach((n, i) => {
        if (n.retired) m.makeScale(0, 0, 0);
        else m.makeTranslation(n.x, groundZ(n.x, n.y) + placeOffset(n) + entry.h / 2 + surfaceLift, -n.y);
        entry.mesh.setMatrixAt(i, m);
      });
      entry.mesh.instanceMatrix.needsUpdate = true;
      entry.mesh.computeBoundingSphere();
    }
    if (active && ring.visible) placeRing(active);
    for (const n of list) setBeacon(n);
    layoutRouteMarkers();
  }

  // Keep local empty flags in step with director refills on day change.
  function syncDirectorState() {
    if (!director || typeof director.listPlaces !== 'function') return false;
    let fresh = null;
    try { fresh = director.listPlaces(); } catch (e) { fresh = null; }
    if (!Array.isArray(fresh)) return false;
    const map = new Map();
    for (const p of fresh) if (p && typeof p.id === 'string') map.set(p.id, p);
    let changed = false;
    for (const n of list) {
      const p = map.get(n.placeId);
      if (!p) continue;
      const empty = !!p.empty && !leftoverBundle(n.placeId);
      const refillDay = p.refillDay !== undefined && p.refillDay !== null ? Number(p.refillDay) : null;
      if (empty !== n.empty || refillDay !== n.refillDay) {
        n.empty = empty;
        n.refillDay = refillDay;
        changed = true;
        repaint(n);
        if (empty && active === n) {
          active = null; channel = 0; autoSearch = false; ring.visible = false;
          emitPrompt();
        }
      }
    }
    return changed;
  }

  function refreshPlaces() {
    lastDirectorDay = getDay();
    const changed = syncDirectorState();
    if (changed) emitPrompt();
    return changed;
  }

  function complete(node) {
    if (!node || node.empty) return false;
    let found = null;
    let refillDay = null;
    let directorEvents = null;
    pendingError = null;
    const priorLeftover = leftoverBundle(node.placeId);
    if (priorLeftover) {
      // Return trip: collect what the full pack left behind; no new roll,
      // the director's refill clock is untouched.
      found = {
        placeId: node.placeId, rarity: 'common', rarityLabel: 'Leftover',
        bundle: { ...priorLeftover }, label: 'leftover haul', odds: null, jackpot: false,
      };
    } else if (director) {
      let ctx;
      try {
        ctx = {
          day: getDay(),
          flow: getFlow(),
          needs: getNeeds(),
          wallet: getWallet(),
          keys: getKeys(),
          entity: getEntity(),
        };
      } catch (e) { ctx = { day: getDay() }; }
      let res;
      try { res = director.search(node.placeId, { ...ctx, deferEvents: true }); }
      catch (e) { res = { ok: false, reason: 'loot-failed', message: 'Search failed: ' + (e && e.message ? e.message : e) }; }
      if (!res || !res.ok) {
        const reason = (res && res.reason) || 'loot-failed';
        const message = (res && res.message) || 'Search failed';
        pendingError = { ok: false, reason, message };
        emit('error:hud', { message: String(message).slice(0, 80), reason, source: 'loot' });
        channel = 0;
        autoSearch = false;
        ring.visible = false;
        ringNode = -1;
        return false;
      }
      found = res.found;
      refillDay = res.refillDay;
      directorEvents = Array.isArray(res.events) ? res.events : [];
    } else {
      let roll;
      try { roll = rollLoot(node.kind, legacyRng); }
      catch (e) { roll = { rarity: 'common', rarityLabel: RARITY_LABEL.common, bundle: { wood: 1 }, label: '1 wood' }; }
      found = {
        placeId: node.placeId,
        rarity: roll.rarity,
        rarityLabel: roll.rarityLabel || RARITY_LABEL[roll.rarity] || roll.rarity,
        bundle: roll.bundle || {},
        label: roll.label || '',
        odds: null,
        jackpot: false,
      };
    }
    if (refillDay !== null && refillDay !== undefined) node.refillDay = Number(refillDay);
    if (!priorLeftover) {
      if (node.place && node.place.lootTheme) {
        const themeRng = makeRng(hash32('theme', seed, node.placeId, getDay()));
        const themed = rollThemedLoot(node.place.lootTheme, themeRng);
        found.bundle = { ...themed };
        found.label = Object.entries(themed).map(([k, v]) => v + ' ' + k).join(', ');
      }
      let lockpickGain = 0;
      if (node.place) {
        const pickRng = makeRng(hash32('lockpick', seed, node.placeId, getDay()));
        const sp = spawnPoint();
        const nearSpawn = Number.isFinite(Number(node.x)) && Number.isFinite(Number(node.y))
          && Math.hypot(Number(node.x) - sp.x, Number(node.y) - sp.y) <= EARLY_LOCKPICK_RANGE_M;
        const earlyFind = !!node.place.guaranteeLockpick || nearSpawn;
        lockpickGain = maybeLockpick(node.place, pickRng, earlyFind);
        if (lockpickGain) {
          found.lockpick = lockpickGain;
          found.label = (found.label ? found.label + ', ' : '') + lockpickGain + ' lockpick';
        }
      }
    }
    // Capacity gate: only `added` enters the haul/backpack; `leftover`
    // stays at the place (the gate persists it) and the node stays
    // searchable until it is collected. Never silently deleted.
    let gate = null;
    if (lootGate) {
      try { gate = lootGate({ ...(found.bundle || {}) }, node.placeId); } catch (e) { gate = null; }
    }
    const addedBundle = gate && gate.added ? gate.added : (found.bundle || {});
    const leftover = gate && gate.leftover ? gate.leftover : {};
    found.added = { ...addedBundle };
    found.leftover = { ...leftover };
    found.packFull = itemsTotal(leftover) > 0;
    node.empty = !found.packFull;
    for (const [k, n] of Object.entries(addedBundle)) {
      if (!INVENTORY_KEYS.includes(k)) continue;
      const add = Math.max(0, Math.round(Number(n) || 0));
      if (add) inv[k] = (inv[k] || 0) + add;
    }
    // Emit search events after the gate so listeners see the final bundle,
    // added/leftover and noise radius. The director deferred its own emission.
    const noiseRadius = Number(node.place && node.place.noiseRadius) || 12;
    const outEvents = [];
    if (!priorLeftover) {
      if (directorEvents) {
        for (const ev of directorEvents) {
          if (!ev || typeof ev.type !== 'string') continue;
          const { type, ...payload } = ev;
          if (type === 'loot:searched' || type === 'loot:found' || type === 'loot:jackpot') {
            payload.bundle = { ...(found.bundle || {}) };
            payload.label = found.label || payload.label;
          }
          if (type === 'loot:searched' || type === 'loot:found') {
            payload.added = { ...addedBundle };
            payload.leftover = { ...leftover };
            payload.packFull = found.packFull;
            if (!Number.isFinite(Number(payload.noiseRadius))) payload.noiseRadius = noiseRadius;
          }
          if (type === 'loot:found') {
            if (found.rarityLabel) payload.rarityLabel = found.rarityLabel;
            if (found.lockpick) payload.lockpick = found.lockpick;
          }
          outEvents.push({ type, ...payload });
        }
      } else if (!director) {
        outEvents.push({
          type: 'loot:searched', placeId: node.placeId, day: getDay(),
          rarity: found.rarity, bundle: { ...(found.bundle || {}) }, label: found.label,
          jackpot: false, added: { ...addedBundle }, leftover: { ...leftover },
          packFull: found.packFull, noiseRadius,
        });
        outEvents.push({
          type: 'loot:found', placeId: node.placeId, rarity: found.rarity,
          rarityLabel: found.rarityLabel, bundle: { ...(found.bundle || {}) }, label: found.label,
          jackpot: false, added: { ...addedBundle }, leftover: { ...leftover },
          packFull: found.packFull, noiseRadius,
          ...(found.lockpick ? { lockpick: found.lockpick } : {}),
        });
      }
    }
    if (found.packFull) {
      outEvents.push({
        type: 'loot:pack-full', placeId: node.placeId,
        added: { ...addedBundle }, leftover: { ...leftover },
      });
    }
    if (outEvents.length) {
      if (onEvent) {
        for (const ev of outEvents) {
          const { type, ...payload } = ev;
          emit(type, payload);
        }
      } else if (director && typeof director.emitEvents === 'function') {
        try { director.emitEvents(outEvents); } catch (e) { /* callbacks never break search */ }
      }
    }
    pendingFound = found;
    repaint(node);
    channel = 0;
    autoSearch = false;
    ring.visible = false;
    ringNode = -1;
    active = null;
    promptNode = null;
    emitPrompt();
    return true;
  }

  // One tap starts the short search; it finishes without holding the finger.
  function tap() {
    if (!active || active.empty) return false;
    const started = !autoSearch || channel === 0;
    if (!autoSearch) channel = 0;
    autoSearch = true;
    if (ringNode !== active.index) {
      ringNode = active.index;
      placeRing(active);
    }
    const dur = effectiveSearchSeconds();
    if (started) emit('loot:search-start', { placeId: active.placeId, seconds: dur });
    updateRing(Math.max(0.001, channel / dur));
    return true;
  }

  function cancelTap() {
    autoSearch = false;
    channel = 0;
    ring.visible = false;
  }

  function update(dt, player, interactHeld) {
    if (director) {
      const day = getDay();
      if (day !== lastDirectorDay) {
        lastDirectorDay = day;
        syncDirectorState();
      }
    }
    const near = nearestNode(player);
    const shown = nearestNode(player, PROMPT_REACH_M);
    if (shown !== promptNode) {
      promptNode = shown;
      emitPrompt();
    }
    const kept = active && !active.empty && (autoSearch
      || (interactHeld && channel > 0 && Math.hypot(active.x - player.x, active.y - player.y) <= SEARCH_KEEP_M));
    const keep = kept;
    if (!keep && near !== active) {
      active = near;
      channel = 0;
      autoSearch = false;
      ringNode = -1;
      ring.visible = false;
    }
    if (!active) {
      ring.visible = false;
      return;
    }
    if (interactHeld || autoSearch) {
      const dur = effectiveSearchSeconds();
      channel = Math.min(dur, channel + Math.max(0, dt));
      if (ringNode !== active.index) {
        ringNode = active.index;
        placeRing(active);
      }
      updateRing(channel / dur);
      if (channel >= dur) complete(active);
    } else {
      channel = 0;
      ring.visible = false;
    }
  }

  function interactNow() {
    return complete(active);
  }

  function consume(key, amount = 1) {
    if (!INVENTORY_KEYS.includes(key)) return 0;
    const n = Math.max(0, (inv[key] || 0) - Math.max(0, Math.floor(Number(amount) || 0)));
    inv[key] = n;
    return n;
  }

  const api = {
    group,
    update,
    refreshGround,
    reseatPlaces,
    refreshPlaces,
    nodes: () => list.map((n) => ({ x: n.x, y: n.y, kind: n.kind, index: n.index, empty: n.empty, routeStop: !!n.routeStop })),
    routeMarkers: () => routeMarkerCensus(),
    places: () => list.filter((n) => !n.retired).map((n) => {
      const base = n.place ? { ...n.place } : {
        id: n.placeId, kind: n.placeKind || 'container', x: n.x, y: n.y,
        access: n.access, risk: 1, noiseRadius: 12, respawn: n.respawn,
      };
      return { ...base, id: n.placeId, empty: n.empty, refillDay: n.refillDay };
    }),
    promptText: () => promptTextFor(promptNode),
    nearby: () => active,
    cueNode: () => promptNode,
    interactNow,
    consume,
    tap,
    cancelTap,
    isSearching: () => autoSearch,
    searchSeconds: () => baseSearchSeconds,
    effectiveSearchSeconds: () => effectiveSearchSeconds(),
    takeFound() {
      const f = pendingFound;
      pendingFound = null;
      return f;
    },
    takeError() {
      const e = pendingError;
      pendingError = null;
      return e;
    },
    inventory: () => ({ ...inv }),
    haulWeight: () => Math.round(itemsWeight(inv) * 100) / 100,
    serialize: () => ({
      v: 1,
      inventory: { ...inv },
      empty: list.filter(n => n.empty).map(n => n.index),
    }),
    load(data) {
      for (const k of INVENTORY_KEYS) inv[k] = 0;
      if (data && data.inventory) {
        for (const k of INVENTORY_KEYS) {
          const v = Number(data.inventory[k]);
          inv[k] = Number.isFinite(v) && v > 0 ? Math.round(v) : 0;
        }
        // Old scavenge saves use scrap/meds; accept only here, in the old loader.
        const invIn = data.inventory;
        if (invIn.metal === undefined && invIn.scrap !== undefined) {
          const v = Number(invIn.scrap); if (Number.isFinite(v) && v > 0) inv.metal = Math.round(v);
        }
        if (invIn.cloth === undefined && invIn.meds !== undefined) {
          const v = Number(invIn.meds); if (Number.isFinite(v) && v > 0) inv.cloth = Math.round(v);
        }
        for (const [alias, canonical] of Object.entries(LEGACY_RESOURCE_ALIASES)) {
          if (!INVENTORY_KEYS.includes(canonical)) continue;
          if (invIn[canonical] === undefined && invIn[alias] !== undefined) {
            const v = Number(invIn[alias]); if (Number.isFinite(v) && v > 0) inv[canonical] = Math.round(v);
          }
        }
      }
      const hasEmpty = Array.isArray(data && data.empty);
      const empties = new Set(hasEmpty ? data.empty : []);
      for (const n of list) {
        if (hasEmpty) n.empty = empties.has(n.index) && !leftoverBundle(n.placeId);
        repaint(n);
      }
      active = null;
      promptNode = null;
      channel = 0;
      autoSearch = false;
      pendingFound = null;
      pendingError = null;
      ringNode = -1;
      ring.visible = false;
      if (director && !hasEmpty) syncDirectorState();
      emitPrompt();
    },
    reset() {
      for (const k of INVENTORY_KEYS) inv[k] = 0;
      for (const n of list) { n.empty = false; n.refillDay = null; repaint(n); }
      active = null;
      promptNode = null;
      channel = 0;
      autoSearch = false;
      pendingFound = null;
      pendingError = null;
      ringNode = -1;
      ring.visible = false;
      emitPrompt();
    },
    get drawCalls() {
      // Loot meshes/models + beacon beams + beacon diamonds + search ring
      // + the 3 route-stop marker meshes (0 when no route stops placed).
      const base = modelNodes.size ? meshes.length + modelNodes.size : meshes.length;
      return base + 3 + routeMarkerMeshes.length;
    },
  };
  return api;
}
