// Placement consumer (Layout A): named street signs, new-asset parked
// cars, full driveways from the actual road to the building.
//
// Renders data/game/placement.json (built by tools/build_placement_data.py
// from the placement hooks; anchors/ends are verbatim hook ends in
// town.json scene metres -- actual Rogersville roads are read-only and
// nothing here moves a road). New assets only: parked cars are the modeled
// GLBs named by each record's model_id (sedan/suv/pickup/farm-pickup/
// trail-suv/taxi/police-cruiser/prop-burned-car); a car whose GLB did not
// load spawns nothing and gets no collider (no old box stand-ins, no
// invisible walls). Sign blades carry the real road names from the data
// in one runtime text atlas. Driveways are segmented ground strips from
// the road end to the building end (concrete town / gravel rural).
//
// Ground authority: every instance/vertex is seated through the shared
// groundAuthority and reseated on every upgrade (DEM -> grid -> mesh).
// Cars are distance-selected to 700 m around the player (update), like
// the Layout A building consumer, so submitted triangles stay bounded.
//
// Safety invariants, re-checked at runtime (data can be hand-edited):
// - no sign/car within 30 m of the Lee Street lot, 20 m of the 1205
//   claim lot; no car within 12 m of the 1295 spawn. Driveways at
//   1295/1205 are exempt -- the actual drives are the Day-1 look -- but
//   no driveway strip crosses the Lee Street lot clearance.
// - cars keep >=5 m driveway clearance and >=3 m building/door clearance;
// - car colliders are the visible (scaled GLB) footprint and exist only
//   while the layer is visible and the model actually spawned.
// Bad records are rejected and counted, never thrown.
//
// API:
//   sanitizePlacementData(doc) -> { signs, cars, aprons, rejected }
//   carColliderPts(car, footprint?) -> [[x, y], ...] scene metres
//   carModelFor(id, roadName) -> deterministic new-asset model id
//   signAtlasLayout(names) -> { cols, rows, cellW, cellH, cells: Map }
//   drivewaySegments(apron) -> [{ a, b, widthA, widthB }, ...]
//   createPlacementConsumer({ scene, groundAuthority, groundHeight, data,
//                             colliderSink, modelPack | templates })
//     -> { group, colliders, counts, rejected, skipped, setVisible(v),
//          update(x, y), reseat(), dispose(), debug() }

import * as THREE from './three.module.js';
import { carGrounding } from './terrain_grounding.js';
import { mergeTemplateMeshes } from './layout_visual_consumer.js';

export const BASE_LOT = { x: 2196, y: -2446, clearM: 30 };
export const HOME_1205 = { x: 150, y: -685, clearM: 20 };
export const SPAWN_1295 = { x: 26, y: -630, clearM: 12 };
export const PLACEMENT_CAPS = { signs: 260, cars: 260, aprons: 520 };
export const CAR_MODEL_IDS = Object.freeze([
  'sedan', 'suv', 'pickup', 'farm-pickup', 'trail-suv',
  'taxi', 'police-cruiser', 'prop-burned-car',
]);
export const PLACEMENT_VIEW_RADIUS_M = 700;
const CAR_DRIVEWAY_CLEAR_M = 5.0;
const CAR_BUILDING_CLEAR_M = 3.0;
const DRIVE_SEGMENT_M = 6.0;

const finite = v => typeof v === 'number' && Number.isFinite(v);
const anchorOk = a => Array.isArray(a) && a.length === 2 && finite(a[0]) && finite(a[1]);
const distTo = (a, p) => Math.hypot(a[0] - p.x, a[1] - p.y);

function segPointDist(p, a, b) {
  const ex = b[0] - a[0], ey = b[1] - a[1];
  const l2 = ex * ex + ey * ey || 1e-9;
  const t = Math.min(1, Math.max(0, ((p.x - a[0]) * ex + (p.y - a[1]) * ey) / l2));
  return Math.hypot(p.x - (a[0] + ex * t), p.y - (a[1] + ey * t));
}

// Mirror of tools/build_placement_data.py car_model_id (FNV-1a + pools);
// the node test cross-checks every shipped record against this.
export function carModelFor(id, roadName) {
  let h = 2166136261;
  const s = String(id || '');
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  const roll = (h >>> 0) % 1000;
  const road = String(roadName || '');
  if (roll < 18 && !road.includes('Turner Lindsey')) return 'prop-burned-car';
  const pool = road.includes('Highway 72') || road.includes('Highway 207')
    ? [['sedan', 420], ['suv', 260], ['pickup', 200], ['taxi', 60], ['police-cruiser', 60]]
    : road.includes('County')
      ? [['farm-pickup', 340], ['pickup', 300], ['sedan', 180], ['trail-suv', 120], ['suv', 60]]
      : [['sedan', 420], ['suv', 280], ['pickup', 200], ['farm-pickup', 60], ['trail-suv', 40]];
  let acc = 0;
  for (const [model, weight] of pool) {
    acc += weight;
    if (roll < acc) return model;
  }
  return pool[pool.length - 1][0];
}

export function sanitizePlacementData(doc) {
  const signs = [], cars = [], aprons = [], rejected = [];
  const reject = (id, reason) => rejected.push({ id: id || null, reason });
  if (!doc || typeof doc !== 'object') {
    reject(null, 'not-an-object');
    return { signs, cars, aprons, rejected };
  }
  if (doc.frame && !String(doc.frame).includes('scene metres')) {
    reject(null, 'wrong-frame');
    return { signs, cars, aprons, rejected };
  }
  const seen = new Set();
  const take = (rows, cap, check, out) => {
    for (const r of Array.isArray(rows) ? rows : []) {
      const id = r && typeof r.id === 'string' ? r.id : null;
      if (!id || !anchorOk(r.anchor)) { reject(id, 'bad-anchor'); continue; }
      if (seen.has(id)) { reject(id, 'duplicate'); continue; }
      const reason = check(r);
      if (reason) { reject(id, reason); continue; }
      if (out.length >= cap) { reject(id, 'cap'); continue; }
      seen.add(id);
      out.push(r);
    }
  };
  take(doc.street_signs, PLACEMENT_CAPS.signs, r => {
    if (!Array.isArray(r.names) ||
        r.names.filter(n => typeof n === 'string' && n).length < 2) {
      return 'needs-two-names';
    }
    if (distTo(r.anchor, BASE_LOT) < BASE_LOT.clearM) return 'base-lot';
    if (distTo(r.anchor, HOME_1205) < HOME_1205.clearM) return 'home-1205';
    return null;
  }, signs);
  take(doc.parked_cars, PLACEMENT_CAPS.cars, r => {
    if (!finite(r.heading_deg)) return 'bad-heading';
    if (!finite(r.length_m) || r.length_m < 3 || r.length_m > 6.5) return 'bad-length';
    if (!finite(r.width_m) || r.width_m < 1.4 || r.width_m > 2.2) return 'bad-width';
    if (r.model_id !== undefined && !CAR_MODEL_IDS.includes(r.model_id)) {
      return 'bad-model'; // new modeled assets only, never an old stand-in
    }
    if (distTo(r.anchor, BASE_LOT) < BASE_LOT.clearM) return 'base-lot';
    if (distTo(r.anchor, HOME_1205) < HOME_1205.clearM) return 'home-1205';
    if (distTo(r.anchor, SPAWN_1295) < SPAWN_1295.clearM) return 'spawn-1295';
    if (r.driveway_clear_m !== null && r.driveway_clear_m !== undefined &&
        (!finite(r.driveway_clear_m) || r.driveway_clear_m < CAR_DRIVEWAY_CLEAR_M)) {
      return 'blocks-driveway';
    }
    if (r.building_clear_m !== null && r.building_clear_m !== undefined &&
        (!finite(r.building_clear_m) || r.building_clear_m < CAR_BUILDING_CLEAR_M)) {
      return 'blocks-door';
    }
    if (r.model_id === undefined) r.model_id = carModelFor(r.id, r.road_name);
    return null;
  }, cars);
  take(doc.driveway_aprons, PLACEMENT_CAPS.aprons, r => {
    if (!finite(r.heading_deg)) return 'bad-heading';
    if (!finite(r.length_m) || r.length_m < 1 || r.length_m > 500) return 'bad-length';
    if (!finite(r.width_m) || r.width_m < 2 || r.width_m > 4.5) return 'bad-width';
    if (r.surface !== undefined && r.surface !== 'concrete' && r.surface !== 'gravel') {
      return 'bad-surface';
    }
    if (!anchorOk(r.end)) {
      // Pre-Layout-A data: derive the building end from heading/length.
      const rad = r.heading_deg * Math.PI / 180;
      r.end = [r.anchor[0] + Math.cos(rad) * r.length_m,
               r.anchor[1] + Math.sin(rad) * r.length_m];
    }
    if (segPointDist(BASE_LOT, r.anchor, r.end) < BASE_LOT.clearM) return 'base-lot';
    if (r.surface === undefined) r.surface = r.length_m > 28 ? 'gravel' : 'concrete';
    return null;
  }, aprons);
  return { signs, cars, aprons, rejected };
}

// Footprint corners in scene metres. footprint defaults to the record's
// length/width; the consumer passes the scaled GLB footprint so the
// collider is exactly what is visible.
export function carColliderPts(car, footprint) {
  const rad = car.heading_deg * Math.PI / 180;
  const fx = Math.cos(rad), fy = Math.sin(rad);
  const px = -fy, py = fx;
  const hl = (footprint ? footprint[0] : car.length_m) / 2;
  const hw = (footprint ? footprint[1] : car.width_m) / 2;
  const [x, y] = car.anchor;
  return [
    [x + fx * hl + px * hw, y + fy * hl + py * hw],
    [x + fx * hl - px * hw, y + fy * hl - py * hw],
    [x - fx * hl - px * hw, y - fy * hl - py * hw],
    [x - fx * hl + px * hw, y - fy * hl + py * hw],
  ];
}

// One atlas cell per unique road name (148 in the shipped data).
export function signAtlasLayout(names) {
  const unique = [...new Set(names)].sort();
  const cols = 4, cellW = 512, cellH = 64;
  const rows = Math.max(1, Math.ceil(unique.length / cols));
  const cells = new Map(unique.map((name, i) => [name, {
    col: i % cols, row: Math.floor(i / cols),
    u0: (i % cols) / cols, u1: ((i % cols) + 1) / cols,
    // Canvas y grows down, texture v grows up.
    v1: 1 - Math.floor(i / cols) / rows, v0: 1 - (Math.floor(i / cols) + 1) / rows,
  }]));
  return { unique, cols, rows, cellW, cellH, cells };
}

// Segment a driveway strip so it follows the ground; the road-end
// segment flares wider (the apron mouth where it meets the actual road).
export function drivewaySegments(apron) {
  const [ax, ay] = apron.anchor;
  const [bx, by] = apron.end;
  const len = Math.hypot(bx - ax, by - ay) || apron.length_m || 1;
  const n = Math.max(1, Math.ceil(len / DRIVE_SEGMENT_M));
  const segs = [];
  for (let i = 0; i < n; i++) {
    const t0 = i / n, t1 = (i + 1) / n;
    segs.push({
      a: [ax + (bx - ax) * t0, ay + (by - ay) * t0],
      b: [ax + (bx - ax) * t1, ay + (by - ay) * t1],
      widthA: i === 0 ? apron.width_m + 1.0 : apron.width_m,
      widthB: apron.width_m,
    });
  }
  return segs;
}

function makeSignTexture(layout) {
  if (typeof document === 'undefined' || !document.createElement) return null;
  try {
    const canvas = document.createElement('canvas');
    canvas.width = layout.cols * layout.cellW;
    canvas.height = layout.rows * layout.cellH;
    const ctx = canvas.getContext('2d');
    if (!ctx) return null;
    ctx.fillStyle = '#2e5d43';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (const name of layout.unique) {
      const cell = layout.cells.get(name);
      const x = cell.col * layout.cellW, y = cell.row * layout.cellH;
      ctx.strokeStyle = 'rgba(255,255,255,0.85)';
      ctx.lineWidth = 3;
      ctx.strokeRect(x + 4, y + 4, layout.cellW - 8, layout.cellH - 8);
      let size = 36;
      ctx.font = `bold ${size}px sans-serif`;
      while (size > 16 && ctx.measureText(name).width > layout.cellW - 40) {
        size -= 2;
        ctx.font = `bold ${size}px sans-serif`;
      }
      ctx.fillStyle = '#ffffff';
      ctx.fillText(name, x + layout.cellW / 2, y + layout.cellH / 2 + 1);
    }
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.generateMipmaps = true;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.anisotropy = 2;
    return tex;
  } catch (e) {
    return null; // plain blades beat a dead town
  }
}

export function createPlacementConsumer({
  scene = null, groundAuthority = null, groundHeight = null, visualGroundHeight = null, data,
  colliderSink = null, modelPack = null, templates = null,
  viewRadiusM: viewRadiusInit = PLACEMENT_VIEW_RADIUS_M,
} = {}) {
  let viewRadiusM = viewRadiusInit;
  const { signs, cars, aprons, rejected } = sanitizePlacementData(data);
  const height = typeof visualGroundHeight === 'function' ? visualGroundHeight
    : typeof groundHeight === 'function' ? groundHeight
    : groundAuthority && typeof groundAuthority.height === 'function'
      ? (x, y) => groundAuthority.height(x, y)
      : () => 0;
  const templateFor = id => {
    if (templates) return templates instanceof Map ? templates.get(id) : templates[id];
    return modelPack && typeof modelPack.peek === 'function' ? modelPack.peek(id) : null;
  };

  const group = new THREE.Group();
  group.name = 'placement-consumer';
  const disposables = [];
  const track = o => { disposables.push(o); return o; };
  const mat = (color, extra = {}) => track(new THREE.MeshStandardMaterial({
    color, roughness: 0.92, metalness: 0, ...extra,
  }));

  // --- signs: instanced poles + merged named blades (both faces read) ---
  const bladeSpecs = [];
  for (const s of signs) {
    const [x, y] = s.anchor;
    const j = anchorOk(s.junction) ? s.junction : [x + 1, y];
    const base = Math.atan2(j[1] - y, j[0] - x) + Math.PI / 2;
    s.names.slice(0, 2).forEach((name, k) => {
      bladeSpecs.push({
        x, y, name, angle: base + k * Math.PI / 2, lift: k ? 2.08 : 2.36,
        len: Math.min(1.9, Math.max(0.9, 0.7 + name.length * 0.055)),
      });
    });
  }
  const atlas = signAtlasLayout(bladeSpecs.map(b => b.name));
  const signTex = makeSignTexture(atlas);
  if (signTex) track(signTex);

  let poleMesh = null;
  if (signs.length) {
    poleMesh = new THREE.InstancedMesh(
      track(new THREE.CylinderGeometry(0.045, 0.045, 2.6, 6)),
      mat(0x6f7377), signs.length);
    poleMesh.receiveShadow = true;
    poleMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    poleMesh.frustumCulled = true;
    poleMesh.matrixAutoUpdate = false;
    group.add(poleMesh);
  }
  // 2 faces x 2 triangles per blade.
  const bladePos = new Float32Array(bladeSpecs.length * 4 * 4 * 3);
  const bladeUv = new Float32Array(bladeSpecs.length * 4 * 4 * 2);
  let bladeMesh = null;
  if (bladeSpecs.length) {
    const idx = [];
    for (let i = 0; i < bladeSpecs.length * 2; i++) {
      const o = i * 4;
      idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
    }
    const geo = track(new THREE.BufferGeometry());
    geo.setAttribute('position', new THREE.BufferAttribute(bladePos, 3));
    geo.setAttribute('uv', new THREE.BufferAttribute(bladeUv, 2));
    geo.setIndex(idx);
    bladeMesh = new THREE.Mesh(geo, signTex
      ? track(new THREE.MeshStandardMaterial({
          map: signTex, roughness: 0.7, metalness: 0, side: THREE.DoubleSide,
        }))
      : mat(0x2e5d43, { side: THREE.DoubleSide }));
    bladeMesh.frustumCulled = true;
    bladeMesh.matrixAutoUpdate = false;
    group.add(bladeMesh);
    // UVs are static (atlas layout fixed at build).
    bladeSpecs.forEach((b, i) => {
      const cell = atlas.cells.get(b.name);
      for (let face = 0; face < 2; face++) {
        const o = (i * 2 + face) * 8;
        const us = face === 0
          ? [cell.u0, cell.u1, cell.u1, cell.u0]
          : [cell.u1, cell.u0, cell.u0, cell.u1]; // back face reads correctly
        const vs = [cell.v0, cell.v0, cell.v1, cell.v1];
        for (let k = 0; k < 4; k++) {
          bladeUv[o + k * 2] = us[k];
          bladeUv[o + k * 2 + 1] = vs[k];
        }
      }
    });
  }

  // --- driveways: merged segmented strips, one mesh per surface ---
  const driveMeshes = [];
  for (const [surface, color] of [['concrete', 0x8b8d89], ['gravel', 0x9a8f7a]]) {
    const segs = aprons.filter(a => a.surface === surface)
      .flatMap(a => drivewaySegments(a));
    if (!segs.length) continue;
    const pos = new Float32Array(segs.length * 4 * 3);
    const idx = [];
    segs.forEach((_, i) => {
      const o = i * 4;
      idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
    });
    const geo = track(new THREE.BufferGeometry());
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setIndex(idx);
    const mesh = new THREE.Mesh(geo, mat(color, {
      polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
    }));
    mesh.receiveShadow = true;
    mesh.frustumCulled = true;
    mesh.matrixAutoUpdate = false;
    group.add(mesh);
    driveMeshes.push({ mesh, segs, pos, surface });
  }
  const drivewaySegmentCount = driveMeshes.reduce((n, d) => n + d.segs.length, 0);

  // --- cars: new GLB templates, merged per material, instanced ---
  const models = new Map(); // modelId -> merged template | null
  const spawned = [];       // { car, scale, footprint, model }
  const skipped = [];
  const byModel = {};
  for (const car of cars) {
    if (!models.has(car.model_id)) {
      const template = templateFor(car.model_id);
      models.set(car.model_id, template ? mergeTemplateMeshes(template) : null);
    }
    const model = models.get(car.model_id);
    if (!model) {
      skipped.push({ id: car.id, modelId: car.model_id, reason: 'model-not-loaded' });
      continue;
    }
    // GLB length runs along local Z, front -Z, ground pivot at bbox base.
    const nominalLen = model.nominal[1], nominalWid = model.nominal[0];
    const scale = Math.min(1.1, Math.max(0.7, car.length_m / Math.max(nominalLen, 0.001)));
    spawned.push({
      car, scale, model,
      footprint: [nominalLen * scale, nominalWid * scale],
    });
    byModel[car.model_id] = (byModel[car.model_id] || 0) + 1;
  }
  const carSlots = [];
  const perModel = new Map();
  for (const entry of spawned) {
    const id = entry.car.model_id;
    if (!perModel.has(id)) perModel.set(id, { modelId: id, entries: [], meshes: [] });
    perModel.get(id).entries.push(entry);
  }
  let carMeshes = 0;
  for (const slot of perModel.values()) {
    slot.entries[0].model.parts.forEach((part, partIndex) => {
      track(part.geometry);
      const mesh = new THREE.InstancedMesh(part.geometry, part.material, slot.entries.length);
      mesh.name = `placement-car-${slot.modelId}-${partIndex}`;
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.frustumCulled = true;
      mesh.matrixAutoUpdate = false;
      mesh.updateMatrix();
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      group.add(mesh);
      slot.meshes.push(mesh);
      carMeshes++;
    });
    carSlots.push(slot);
  }

  const m4 = new THREE.Matrix4(), rot = new THREE.Matrix4(),
    scl = new THREE.Matrix4(), piv = new THREE.Matrix4(), posM = new THREE.Matrix4();
  const carEul = new THREE.Euler();
  const carQuat = new THREE.Quaternion();
  function carMatrix(entry, out) {
    const { car, scale, model } = entry;
    const [x, y] = car.anchor;
    const headingRad = (Number(car.heading_deg) || 0) * Math.PI / 180;
    // Placement headings are map yaw (0 = +X, 90 = +Y); carGrounding expects
    // the player heading convention (0 = +Y, clockwise).
    const g = carGrounding(x, y, Math.PI / 2 - headingRad, height);
    posM.makeTranslation(x, g.seatY + 0.02, -y);
    // Front -Z -> heading direction (cos h, sin h) in scene metres.
    carEul.set(g.pitch, headingRad - Math.PI / 2, g.roll, 'YXZ');
    carQuat.setFromEuler(carEul);
    rot.makeRotationFromQuaternion(carQuat);
    scl.makeScale(scale, scale, scale);
    piv.makeTranslation(-model.pivot[0], -model.pivot[1], -model.pivot[2]);
    out.multiplyMatrices(posM, rot).multiply(scl).multiply(piv);
    return out;
  }

  let focus = null, visibleCars = 0;
  function writeSlot(slot, near) {
    for (const mesh of slot.meshes) {
      near.forEach((entry, i) => mesh.setMatrixAt(i, carMatrix(entry, m4)));
      mesh.count = near.length;
      mesh.visible = near.length > 0;
      mesh.instanceMatrix.needsUpdate = true;
      if (near.length && typeof mesh.computeBoundingSphere === 'function') {
        mesh.computeBoundingSphere();
      }
    }
  }
  function writeCars() {
    visibleCars = 0;
    const r2 = viewRadiusM * viewRadiusM;
    for (const slot of carSlots) {
      const near = focus
        ? slot.entries.filter(e => {
            const dx = e.car.anchor[0] - focus[0];
            const dy = e.car.anchor[1] - focus[1];
            return dx * dx + dy * dy <= r2;
          })
        : slot.entries;
      writeSlot(slot, near);
      visibleCars += near.length;
    }
    return visibleCars;
  }
  function update(x, y) {
    if (!finite(x) || !finite(y)) return visibleCars;
    if (focus && Math.hypot(x - focus[0], y - focus[1]) < 50) return visibleCars;
    focus = [x, y];
    // Hysteresis: keep cars that were already in the hold ring until the
    // player walks 70 m past the view radius.
    visibleCars = 0;
    const hold = viewRadiusM + 70;
    const r2 = hold * hold;
    for (const slot of carSlots) {
      const near = slot.entries.filter(e => {
        const dx = e.car.anchor[0] - focus[0];
        const dy = e.car.anchor[1] - focus[1];
        return dx * dx + dy * dy <= r2;
      });
      writeSlot(slot, near);
      visibleCars += near.length;
    }
    return visibleCars;
  }

  const q = new THREE.Quaternion(), eul = new THREE.Euler(),
    pos = new THREE.Vector3(), sclV = new THREE.Vector3();
  function reseat() {
    if (poleMesh) {
      signs.forEach((s, i) => {
        eul.set(0, 0, 0); q.setFromEuler(eul);
        pos.set(s.anchor[0], height(s.anchor[0], s.anchor[1]) + 1.3, -s.anchor[1]);
        sclV.set(1, 1, 1);
        m4.compose(pos, q, sclV);
        poleMesh.setMatrixAt(i, m4);
      });
      poleMesh.instanceMatrix.needsUpdate = true;
      if (typeof poleMesh.computeBoundingSphere === 'function') poleMesh.computeBoundingSphere();
    }
    if (bladeMesh) {
      bladeSpecs.forEach((b, i) => {
        const fx = Math.cos(b.angle), fy = Math.sin(b.angle);
        const nx = -fy, ny = fx; // blade normal in scene metres
        const baseY = height(b.x, b.y) + b.lift;
        for (let face = 0; face < 2; face++) {
          const off = face === 0 ? 0.02 : -0.02;
          const cx = b.x + nx * off, cy = b.y + ny * off;
          const corners = [
            [cx - fx * b.len / 2, baseY - 0.11, cy - fy * b.len / 2],
            [cx + fx * b.len / 2, baseY - 0.11, cy + fy * b.len / 2],
            [cx + fx * b.len / 2, baseY + 0.11, cy + fy * b.len / 2],
            [cx - fx * b.len / 2, baseY + 0.11, cy - fy * b.len / 2],
          ];
          corners.forEach(([px, py, pyScene], k) => {
            const o = ((i * 2 + face) * 4 + k) * 3;
            bladePos[o] = px;
            bladePos[o + 1] = py;
            bladePos[o + 2] = -pyScene;
          });
        }
      });
      bladeMesh.geometry.attributes.position.needsUpdate = true;
      bladeMesh.geometry.computeBoundingSphere();
    }
    for (const { mesh, segs, pos: arr } of driveMeshes) {
      segs.forEach((seg, i) => {
        const dx = seg.b[0] - seg.a[0], dy = seg.b[1] - seg.a[1];
        const len = Math.hypot(dx, dy) || 1;
        const px = -dy / len, py = dx / len;
        const corners = [
          [seg.a[0] + px * seg.widthA / 2, seg.a[1] + py * seg.widthA / 2],
          [seg.a[0] - px * seg.widthA / 2, seg.a[1] - py * seg.widthA / 2],
          [seg.b[0] - px * seg.widthB / 2, seg.b[1] - py * seg.widthB / 2],
          [seg.b[0] + px * seg.widthB / 2, seg.b[1] + py * seg.widthB / 2],
        ];
        corners.forEach(([cx, cy], k) => {
          const o = (i * 4 + k) * 3;
          arr[o] = cx;
          // Apron meets the finished road layers (ROAD_LAYER_H: apron
          // 0.008, shoulder 0.018, asphalt 0.030 above drawn terrain);
          // seat just above the terrain apron and under the asphalt.
          arr[o + 1] = (visualGroundHeight ? visualGroundHeight(cx, cy) : height(cx, cy)) + 0.012;
          arr[o + 2] = -cy;
        });
      });
      mesh.geometry.attributes.position.needsUpdate = true;
      mesh.geometry.computeVertexNormals();
      mesh.geometry.computeBoundingSphere();
    }
    writeCars();
  }
  reseat();
  const unregister = groundAuthority && typeof groundAuthority.register === 'function'
    ? groundAuthority.register(() => reseat()) : null;
  if (scene) scene.add(group);

  const colliders = spawned.map(({ car, footprint }) => {
    const pts = carColliderPts(car, footprint);
    return {
      id: car.id, kind: 'parked_car', pts,
      minx: Math.min(...pts.map(p => p[0])), maxx: Math.max(...pts.map(p => p[0])),
      miny: Math.min(...pts.map(p => p[1])), maxy: Math.max(...pts.map(p => p[1])),
    };
  });
  let visible = true, disposed = false;
  function syncColliders() {
    if (!colliderSink) return;
    for (const c of colliders) {
      const at = colliderSink.indexOf(c);
      if (visible && at < 0) colliderSink.push(c);
      if (!visible && at >= 0) colliderSink.splice(at, 1);
    }
  }
  syncColliders();

  const counts = {
    signs: signs.length, cars: cars.length, aprons: aprons.length,
    carsSpawned: spawned.length, carsSkipped: skipped.length,
    signNames: atlas.unique.length, drivewaySegments: drivewaySegmentCount,
    byModel,
  };
  return {
    group, colliders, rejected, skipped, counts,
    get visible() { return visible; },
    setVisible(v) {
      visible = !!v;
      group.visible = visible;
      syncColliders(); // colliders = visible, always
    },
    update, reseat,
    // Governor rung: shrink the parked-car distance set with the buildings.
    setViewRadius(viewM) {
      if (typeof viewM === 'number' && Number.isFinite(viewM) && viewM > 0) {
        viewRadiusM = viewM;
        writeCars();
      }
      return visibleCars;
    },
    debug() {
      return {
        counts, rejected: rejected.length,
        colliders: colliders.length,
        collidersInSink: colliderSink
          ? colliders.filter(c => colliderSink.includes(c)).length : null,
        meshes: group.children.length, carMeshes, visibleCars, visible, focus,
        signTexture: !!signTex,
      };
    },
    seatAudit(limit = 24) {
      const out = [];
      const byAnchor = new Map();
      for (const entry of spawned) {
        const car = entry.car;
        if (!car || !Array.isArray(car.anchor)) continue;
        byAnchor.set(car.anchor[0].toFixed(2) + ',' + car.anchor[1].toFixed(2), entry);
      }
      group.traverse((obj) => {
        if (out.length >= limit) return;
        if (!obj.isInstancedMesh || !/^placement-car-/.test(obj.name || '') || !/-0$/.test(obj.name || '')) return;
        const arr = obj.instanceMatrix && obj.instanceMatrix.array;
        if (!arr) return;
        for (let i = 0; i < obj.count && out.length < limit; i++) {
          const x = arr[i * 16 + 12];
          const y = arr[i * 16 + 13];
          const mapY = -arr[i * 16 + 14];
          const entry = byAnchor.get(x.toFixed(2) + ',' + mapY.toFixed(2));
          const headingRad = entry
            ? (Number(entry.car.heading_deg) || 0) * Math.PI / 180
            : 0;
          const g = carGrounding(x, mapY, Math.PI / 2 - headingRad, height);
          out.push({
            id: entry && entry.car ? entry.car.id : obj.name + ':' + i,
            kind: 'car', x, y: mapY,
            baseY: y - 0.02, terrainY: g.seatY,
          });
        }
      });
      return out;
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      visible = false;
      syncColliders();
      if (unregister) unregister();
      if (scene) scene.remove(group);
      for (const d of disposables) if (d.dispose) d.dispose();
    },
  };
}
