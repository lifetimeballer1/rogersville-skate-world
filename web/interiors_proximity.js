// Interiors proximity (Layout A): interior dressing for the new modeled
// buildings, loaded only when the player is near.
//
// Why proximity: Layout A carries 2,536 placements. Dressing every interior
// all the time would submit thousands of prop instances nobody can see
// (fog is ~760 m, interiors are visible through a doorway/window at a few
// metres). So interiors are records, not meshes: a spatial hash over the
// enterable placements, and update(x, y) materialises the nearest few as
// instanced new-asset props. Load radius 45 m, unload radius 60 m
// (hysteresis, so walking a street does not thrash), at most 8 interiors
// live at once, each with 3-5 props: <= 40 instances, one InstancedMesh
// per prop model part.
//
// New assets only: prop pools are modeled ids from models/manifest.json
// (loot-*, base-bedroll, base-workbench). A missing prop GLB spawns
// nothing for that prop — never an old procedural stand-in. Interiors are
// derived only from placements the Layout A visual consumer actually
// spawned (activeIds): if a building model failed to load and the old
// building stayed, no interior is dressed inside it. Ref-only ids are
// already rejected by sanitizeCorridor. The open orchard-coop-stand has
// no interior and is excluded; landmarks (base-1205 etc.) are owned by
// their own systems and are not dressed here.
//
// Deterministic: each interior's prop plan is seeded from its placement
// id (web/prng.js), so the same house has the same interior on every
// device and every visit, and unloading/reloading changes nothing. Props
// sit against the room walls with the centre aisle kept clear for the
// door swing / walk-through the doors lane owns. Room size is the
// placement footprint capped at 16 m (a 34x68 m apartment footprint gets
// a lobby-sized room, not props scattered across a warehouse) and inset,
// so props stay inside even when the building's editable-fit scale
// clamped below the footprint.
//
// Honest limit: building colliders are still the solid town footprints,
// so today these interiors are seen through openings, not walked into.
// interiorAt()/nearest()/searchSpots() are the contract the doors lane
// uses when a building becomes enterable; prop colliders are exposed via
// activeColliders() but deliberately not wired into extraColliders yet
// (they would sit inside the solid building collider).
//
// API:
//   createInteriorsProximity({ scene, groundAuthority, groundHeight,
//     data, modelPack | templates, activeIds,
//     loadRadiusM, unloadRadiusM, maxActive })
//     -> { group, counts, update(x, y), activeInteriors(),
//          nearest(x, y, maxEdgeM), interiorAt(x, y), searchSpots(),
//          activeColliders(), reseat(), setVisible(v), debug(), dispose() }

import * as THREE from './three.module.js';
import { sanitizeCorridor } from './layout_corridor.js';
import { mergeTemplateMeshes } from './layout_visual_consumer.js';
import { hash32, makeRng } from './prng.js';

export const INTERIOR_LOAD_RADIUS_M = 45;
export const INTERIOR_UNLOAD_RADIUS_M = 60;
export const INTERIOR_MAX_ACTIVE = 8;
export const INTERIOR_MAX_PROPS = 5;
const ROOM_CAP_M = 16;
const WALL_INSET_M = 0.9;
const CELL_M = INTERIOR_UNLOAD_RADIUS_M;

// Enterable Layout A models by interior kind. orchard-coop-stand is an
// open stand (no interior); anything not listed gets no interior.
export const INTERIOR_KINDS = Object.freeze({
  'ranch-house': 'dwelling',
  'mobile-home': 'dwelling',
  'lakeside-cabin': 'dwelling',
  'apartment-block': 'dwelling',
  'commercial-storefront': 'shop',
  'deli-mile': 'shop',
  'garage-shed': 'storage',
  'metal-barn': 'storage',
  'self-storage': 'storage',
});

// Modeled new-pack ids only (verified against models/manifest.json in
// tests). No old procedural/Kenney stand-ins, ever.
export const INTERIOR_PROP_POOLS = Object.freeze({
  dwelling: Object.freeze(['loot-fridge', 'loot-duffel', 'loot-crate', 'base-bedroll']),
  shop: Object.freeze(['loot-crate', 'loot-fridge', 'loot-toolbox', 'loot-duffel']),
  storage: Object.freeze(['loot-crate', 'loot-toolbox', 'loot-fuelcan', 'base-workbench']),
});
export const INTERIOR_PROP_IDS = Object.freeze(
  [...new Set(Object.values(INTERIOR_PROP_POOLS).flat())]);

const finite = v => typeof v === 'number' && Number.isFinite(v);

// Local (lx, lz) in the placement frame -> map (x, y). Same rotation
// convention as layout_visual_consumer clearBoxes: rotation.y = yawRad,
// three z = -map y.
export function localToMap(placement, lx, lz) {
  const rad = placement.yaw * Math.PI / 180;
  const cos = Math.cos(rad), sin = Math.sin(rad);
  return [
    placement.anchor[0] + lx * cos + lz * sin,
    placement.anchor[1] + lx * sin - lz * cos,
  ];
}
export function mapToLocal(placement, x, y) {
  const rad = placement.yaw * Math.PI / 180;
  const cos = Math.cos(rad), sin = Math.sin(rad);
  const dx = x - placement.anchor[0], dy = y - placement.anchor[1];
  return [dx * cos + dy * sin, dx * sin - dy * cos];
}

// Deterministic interior plan for one placement: room + wall props.
// Pure (no THREE, no ground), so it is testable and identical everywhere.
export function planInterior(placement) {
  const kind = INTERIOR_KINDS[placement.modelId];
  if (!kind || !placement.anchor || !placement.footprint) return null;
  const room = [
    Math.min(ROOM_CAP_M, Math.max(4, placement.footprint[0] - 1)),
    Math.min(ROOM_CAP_M, Math.max(4, placement.footprint[1] - 1)),
  ];
  const area = room[0] * room[1];
  const propCount = Math.min(INTERIOR_MAX_PROPS, 3 + (area > 120 ? 1 : 0) + (area > 240 ? 1 : 0));
  const rng = makeRng(hash32('interior', placement.id, placement.modelId));
  const pool = INTERIOR_PROP_POOLS[kind];

  // Candidate wall slots, centre aisle (|lx| < 1.2 at either end wall)
  // kept clear for the door/walk-through.
  const hw = room[0] / 2 - WALL_INSET_M, hd = room[1] / 2 - WALL_INSET_M;
  const slots = [];
  for (let t = -0.75; t <= 0.751; t += 0.25) {
    slots.push({ local: [t * hw * 1.6, -hd], yawDeg: 0 });
    slots.push({ local: [t * hw * 1.6, hd], yawDeg: 180 });
    slots.push({ local: [-hw, t * hd * 1.6], yawDeg: 90 });
    slots.push({ local: [hw, t * hd * 1.6], yawDeg: 270 });
  }
  const usable = slots.filter(s =>
    Math.abs(s.local[0]) <= hw + 1e-9 && Math.abs(s.local[1]) <= hd + 1e-9
    && !(Math.abs(s.local[0]) < 1.2 && Math.abs(Math.abs(s.local[1]) - hd) < 1e-9));
  // Seeded shuffle, then greedy pick with separation so props don't stack.
  for (let i = usable.length - 1; i > 0; i--) {
    const j = rng.int(i + 1);
    [usable[i], usable[j]] = [usable[j], usable[i]];
  }
  // Prop ids cycle a seeded shuffle of the pool: no house gets three
  // fridges, and repeats only start once the pool is exhausted.
  const propOrder = [...pool];
  for (let i = propOrder.length - 1; i > 0; i--) {
    const j = rng.int(i + 1);
    [propOrder[i], propOrder[j]] = [propOrder[j], propOrder[i]];
  }
  const props = [];
  for (const slot of usable) {
    if (props.length >= propCount) break;
    if (props.some(p => Math.hypot(p.local[0] - slot.local[0], p.local[1] - slot.local[1]) < 1.8)) continue;
    props.push({
      modelId: propOrder[props.length % propOrder.length],
      local: slot.local,
      yawDeg: slot.yawDeg,
      world: localToMap(placement, slot.local[0], slot.local[1]),
    });
  }
  return {
    id: placement.id, modelId: placement.modelId, kind, zone: placement.zone,
    anchor: placement.anchor, yaw: placement.yaw, footprint: placement.footprint,
    room, props,
  };
}

// Approximate distance to the building edge (0 when inside the footprint
// radius), so a big storefront loads when you reach its wall, not only
// when you reach its centroid.
export function edgeDistanceM(placement, x, y) {
  const d = Math.hypot(x - placement.anchor[0], y - placement.anchor[1]);
  return Math.max(0, d - 0.5 * Math.max(placement.footprint[0], placement.footprint[1]));
}

export function createInteriorsProximity({
  scene = null, groundAuthority = null, groundHeight = null, data,
  modelPack = null, templates = null, activeIds = null,
  loadRadiusM = INTERIOR_LOAD_RADIUS_M,
  unloadRadiusM = INTERIOR_UNLOAD_RADIUS_M,
  maxActive = INTERIOR_MAX_ACTIVE,
} = {}) {
  const height = groundAuthority && typeof groundAuthority.height === 'function'
    ? (x, y) => groundAuthority.height(x, y)
    : typeof groundHeight === 'function' ? groundHeight : () => 0;
  const templateFor = id => {
    if (templates) return templates instanceof Map ? templates.get(id) : templates[id];
    return modelPack && typeof modelPack.peek === 'function' ? modelPack.peek(id) : null;
  };

  const corridor = data && Array.isArray(data.placements) && data.zones && !data.frame
    ? data : sanitizeCorridor(data);
  const onlyActive = activeIds ? new Set(activeIds) : null;
  const records = [];       // enterable placements (interior records)
  const byKind = {};
  let excludedOpen = 0, excludedInactive = 0;
  for (const p of corridor.placements || []) {
    if (!finite(p.yaw) || !p.anchor || !p.footprint) continue;
    if (!INTERIOR_KINDS[p.modelId]) { excludedOpen++; continue; }
    if (onlyActive && !onlyActive.has(p.id)) { excludedInactive++; continue; }
    records.push(p);
    const kind = INTERIOR_KINDS[p.modelId];
    byKind[kind] = (byKind[kind] || 0) + 1;
  }

  // Spatial hash over anchors; query expands by the largest footprint
  // radius so big buildings are found from their wall.
  const maxFootRadius = records.reduce(
    (m, p) => Math.max(m, 0.5 * Math.max(p.footprint[0], p.footprint[1])), 0);
  const hash = new Map();
  for (const p of records) {
    const key = Math.floor(p.anchor[0] / CELL_M) + ',' + Math.floor(p.anchor[1] / CELL_M);
    if (!hash.has(key)) hash.set(key, []);
    hash.get(key).push(p);
  }
  function candidatesNear(x, y, radiusM) {
    const reach = radiusM + maxFootRadius;
    const i0 = Math.floor((x - reach) / CELL_M), i1 = Math.floor((x + reach) / CELL_M);
    const j0 = Math.floor((y - reach) / CELL_M), j1 = Math.floor((y + reach) / CELL_M);
    const out = [];
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
      const bucket = hash.get(i + ',' + j);
      if (bucket) out.push(...bucket);
    }
    return out;
  }

  // Instanced prop meshes: capacity is the hard cap, never the town size.
  const group = new THREE.Group();
  group.name = 'interiors-proximity';
  const capacity = Math.max(1, maxActive * INTERIOR_MAX_PROPS);
  const propMeshes = new Map(); // modelId -> { model, meshes } | null
  let missingPropModels = 0;
  for (const id of INTERIOR_PROP_IDS) {
    const template = templateFor(id);
    const model = template ? mergeTemplateMeshes(template) : null;
    if (!model) { propMeshes.set(id, null); missingPropModels++; continue; }
    const meshes = model.parts.map((part, partIndex) => {
      const mesh = new THREE.InstancedMesh(part.geometry, part.material, capacity);
      mesh.name = `interior-${id}-${partIndex}`;
      mesh.castShadow = false; // inside a building; save the shadow pass
      mesh.receiveShadow = true;
      mesh.frustumCulled = false; // proximity set is the culling
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      mesh.count = 0;
      group.add(mesh);
      return mesh;
    });
    propMeshes.set(id, { model, meshes });
  }
  if (scene) scene.add(group);

  const planCache = new Map();
  const planFor = p => {
    if (!planCache.has(p.id)) planCache.set(p.id, planInterior(p));
    return planCache.get(p.id);
  };

  let active = [];          // interior plans currently materialised
  const activeIdSet = new Set();
  let focus = null, visibleProps = 0, skippedProps = 0;

  const m4 = new THREE.Matrix4(), rot = new THREE.Matrix4(),
    piv = new THREE.Matrix4(), pos = new THREE.Matrix4();
  const matrixPool = [];
  let matrixPoolUsed = 0;
  function takeMatrix() {
    if (!matrixPool[matrixPoolUsed]) matrixPool[matrixPoolUsed] = new THREE.Matrix4();
    return matrixPool[matrixPoolUsed++];
  }
  function writeActive() {
    visibleProps = 0;
    skippedProps = 0;
    matrixPoolUsed = 0;
    const perModel = new Map(); // modelId -> matrices[]
    for (const plan of active) {
      const groundY = height(plan.anchor[0], plan.anchor[1]) + 0.04;
      for (const prop of plan.props) {
        const slot = propMeshes.get(prop.modelId);
        if (!slot) { skippedProps++; continue; }
        pos.makeTranslation(prop.world[0], groundY, -prop.world[1]);
        rot.makeRotationY((plan.yaw + prop.yawDeg) * Math.PI / 180);
        piv.makeTranslation(-slot.model.pivot[0], -slot.model.pivot[1], -slot.model.pivot[2]);
        const matrix = takeMatrix().multiplyMatrices(pos, rot).multiply(piv);
        if (!perModel.has(prop.modelId)) perModel.set(prop.modelId, []);
        perModel.get(prop.modelId).push(matrix);
        visibleProps++;
      }
    }
    for (const [id, slot] of propMeshes) {
      if (!slot) continue;
      const matrices = perModel.get(id) || [];
      for (const mesh of slot.meshes) {
        matrices.forEach((matrix, i) => mesh.setMatrixAt(i, matrix));
        mesh.count = matrices.length;
        mesh.instanceMatrix.needsUpdate = true;
      }
    }
    return visibleProps;
  }

  function update(x, y, force = false) {
    if (!finite(x) || !finite(y)) return active.length;
    if (!force && focus && Math.hypot(x - focus[0], y - focus[1]) < 5) return active.length;
    focus = [x, y];
    const desired = [];
    for (const p of candidatesNear(x, y, unloadRadiusM)) {
      const edge = edgeDistanceM(p, x, y);
      if (edge <= loadRadiusM || (activeIdSet.has(p.id) && edge <= unloadRadiusM)) {
        desired.push({ p, edge });
      }
    }
    desired.sort((a, b) => a.edge - b.edge || (a.p.id < b.p.id ? -1 : 1));
    const next = desired.slice(0, maxActive).map(d => planFor(d.p)).filter(Boolean);
    const nextIds = new Set(next.map(plan => plan.id));
    const changed = nextIds.size !== activeIdSet.size
      || [...nextIds].some(id => !activeIdSet.has(id));
    active = next;
    activeIdSet.clear();
    for (const id of nextIds) activeIdSet.add(id);
    if (changed || force) writeActive();
    return active.length;
  }

  function reseat() { return writeActive(); }
  const unregister = groundAuthority && typeof groundAuthority.register === 'function'
    ? groundAuthority.register(() => reseat()) : null;

  // Nearest enterable interior by edge distance (door/prompt contract).
  function nearest(x, y, maxEdgeM = 6) {
    if (!finite(x) || !finite(y)) return null;
    let best = null;
    for (const p of candidatesNear(x, y, maxEdgeM)) {
      const edge = edgeDistanceM(p, x, y);
      if (edge <= maxEdgeM && (!best || edge < best.edgeDistanceM)) {
        best = { ...planFor(p), edgeDistanceM: edge };
      }
    }
    return best;
  }

  // Interior whose room contains the point, or null. This is the
  // "player is inside" test for when doors make buildings enterable.
  function interiorAt(x, y) {
    if (!finite(x) || !finite(y)) return null;
    for (const p of candidatesNear(x, y, 0)) {
      const plan = planFor(p);
      if (!plan) continue;
      const [lx, lz] = mapToLocal(p, x, y);
      if (Math.abs(lx) <= plan.room[0] / 2 && Math.abs(lz) <= plan.room[1] / 2) return plan;
    }
    return null;
  }

  const counts = {
    placements: (corridor.placements || []).length,
    interiors: records.length,
    byKind,
    excludedOpen,
    excludedInactive,
    missingPropModels,
    loadRadiusM, unloadRadiusM, maxActive,
    capacity,
  };

  let visible = true, disposed = false;
  return {
    group, counts, update, reseat, nearest, interiorAt,
    activeInteriors: () => [...active],
    // Searchable spots inside live interiors, for loot/doors integration.
    // Not wired into loot yet: the door cache remains the search point
    // until buildings are enterable, so loot is never doubled.
    searchSpots: () => active.flatMap(plan => plan.props.filter(prop => propMeshes.get(prop.modelId)).map(prop => ({
      interiorId: plan.id, kind: plan.kind, modelId: prop.modelId,
      x: prop.world[0], y: prop.world[1],
    }))),
    // Prop footprints as rotated rects ({pts} like entrance colliders).
    // Exposed, not wired: see the header note on solid building colliders.
    activeColliders: () => active.flatMap(plan => plan.props.filter(prop => propMeshes.get(prop.modelId)).map(prop => {
      const half = 0.45;
      const corners = [[-half, -half], [half, -half], [half, half], [-half, half]]
        .map(([lx, lz]) => {
          const rad = (plan.yaw + prop.yawDeg) * Math.PI / 180;
          const cos = Math.cos(rad), sin = Math.sin(rad);
          return [prop.world[0] + lx * cos + lz * sin, prop.world[1] + lx * sin - lz * cos];
        });
      return { pts: corners, interiorId: plan.id, modelId: prop.modelId };
    })),
    get visible() { return visible; },
    setVisible(v) { visible = !!v; group.visible = visible; },
    debug() {
      return {
        ...counts, active: active.length, activeIds: [...activeIdSet],
        visibleProps, skippedProps, visible, focus,
      };
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      if (unregister) unregister();
      if (scene) scene.remove(group);
      for (const slot of propMeshes.values()) {
        if (slot) for (const part of slot.model.parts) if (part.owned) part.geometry.dispose();
      }
    },
  };
}
