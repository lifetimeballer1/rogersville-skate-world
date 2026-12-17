// Placement consumer: street-sign blades, parked cars, driveway aprons.
//
// Renders data/game/placement.json (built by tools/build_placement_data.py
// from the PR #21 placement hooks) as cheap instanced/simple meshes. No
// assets, no textures: sign blades are plain markers (names ride in the
// data for a future text pass), cars are three instanced boxes, aprons are
// one merged quad strip. Six draw calls for the whole town layer.
//
// Ground authority: every instance/apron vertex is seated through the
// shared groundAuthority and reseated on every upgrade (DEM -> grid ->
// mesh), exactly like the recorded parked cars in game.js. Nothing here
// caches a stale height.
//
// Safety invariants, re-checked at runtime even though the generator
// already enforces them (data files can be hand-edited):
// - nothing within 30 m of the Lee Street base lot centre (2196, -2446);
// - cars keep >=5 m driveway clearance and >=3 m building/door clearance
//   (the audit's door proxy; the data has no door records);
// - car colliders are exactly the visible body footprint, and they exist
//   only while the group is visible (colliders = visible): hiding the
//   layer for the Blender map removes its colliders from the sink too.
// Bad records are rejected and counted, never thrown: a broken placement
// file must not take the town down with it.
//
// API:
//   sanitizePlacementData(doc) -> { signs, cars, aprons, rejected }
//   carColliderPts(car) -> [[x, y], ...] footprint corners, scene metres
//   createPlacementConsumer({ scene, groundAuthority, groundHeight, data,
//                             colliderSink })
//     -> { group, colliders, counts, rejected, setVisible(v), reseat(),
//          dispose(), debug() }

import * as THREE from './three.module.js';

export const BASE_LOT = { x: 2196, y: -2446, clearM: 30 };
export const PLACEMENT_CAPS = { signs: 260, cars: 260, aprons: 520 };
const CAR_DRIVEWAY_CLEAR_M = 5.0;
const CAR_BUILDING_CLEAR_M = 3.0;
// Muted, quiet-town palette; deterministic pick per car id.
const CAR_COLORS = [0x8a8d90, 0x5d6a72, 0x7a4a42, 0x44586b, 0x6b705c,
  0x9a938a, 0x4c4f57, 0x74584a];

const finite = v => typeof v === 'number' && Number.isFinite(v);
const anchorOk = a => Array.isArray(a) && a.length === 2 && finite(a[0]) && finite(a[1]);
const distBase = a => Math.hypot(a[0] - BASE_LOT.x, a[1] - BASE_LOT.y);

export function sanitizePlacementData(doc) {
  const signs = [], cars = [], aprons = [], rejected = [];
  const reject = (id, reason) => rejected.push({ id: id || null, reason });
  if (!doc || typeof doc !== 'object') {
    reject(null, 'not-an-object');
    return { signs, cars, aprons, rejected };
  }
  if (doc.frame && !String(doc.frame).includes('scene metres')) {
    // Wrong frame would scatter props metres from where they belong.
    reject(null, 'wrong-frame');
    return { signs, cars, aprons, rejected };
  }
  const seen = new Set();
  const take = (rows, cap, kind, check, out) => {
    for (const r of Array.isArray(rows) ? rows : []) {
      const id = r && typeof r.id === 'string' ? r.id : null;
      if (!id || !anchorOk(r.anchor)) { reject(id, 'bad-anchor'); continue; }
      if (seen.has(id)) { reject(id, 'duplicate'); continue; }
      if (distBase(r.anchor) < BASE_LOT.clearM) { reject(id, 'base-lot'); continue; }
      const reason = check(r);
      if (reason) { reject(id, reason); continue; }
      if (out.length >= cap) { reject(id, 'cap'); continue; }
      seen.add(id);
      out.push(r);
    }
  };
  take(doc.street_signs, PLACEMENT_CAPS.signs, 'sign', r => {
    if (!Array.isArray(r.names) || r.names.filter(n => typeof n === 'string' && n).length < 2) {
      return 'needs-two-names';
    }
    return null;
  }, signs);
  take(doc.parked_cars, PLACEMENT_CAPS.cars, 'car', r => {
    if (!finite(r.heading_deg)) return 'bad-heading';
    if (!finite(r.length_m) || r.length_m < 3 || r.length_m > 6.5) return 'bad-length';
    if (!finite(r.width_m) || r.width_m < 1.4 || r.width_m > 2.2) return 'bad-width';
    // null clearance = unbounded (nothing nearby in the audit).
    if (r.driveway_clear_m !== null && r.driveway_clear_m !== undefined &&
        (!finite(r.driveway_clear_m) || r.driveway_clear_m < CAR_DRIVEWAY_CLEAR_M)) {
      return 'blocks-driveway';
    }
    if (r.building_clear_m !== null && r.building_clear_m !== undefined &&
        (!finite(r.building_clear_m) || r.building_clear_m < CAR_BUILDING_CLEAR_M)) {
      return 'blocks-door';
    }
    return null;
  }, cars);
  take(doc.driveway_aprons, PLACEMENT_CAPS.aprons, 'apron', r => {
    if (!finite(r.heading_deg)) return 'bad-heading';
    if (!finite(r.length_m) || r.length_m < 1 || r.length_m > 6) return 'bad-length';
    if (!finite(r.width_m) || r.width_m < 2 || r.width_m > 4.5) return 'bad-width';
    return null;
  }, aprons);
  return { signs, cars, aprons, rejected };
}

// Footprint corners in scene metres: exactly the visible body box
// (length_m x width_m centred on the anchor, aligned to heading_deg).
export function carColliderPts(car) {
  const rad = car.heading_deg * Math.PI / 180;
  const fx = Math.cos(rad), fy = Math.sin(rad);
  const px = -fy, py = fx;
  const hl = car.length_m / 2, hw = car.width_m / 2;
  const [x, y] = car.anchor;
  return [
    [x + fx * hl + px * hw, y + fy * hl + py * hw],
    [x + fx * hl - px * hw, y + fy * hl - py * hw],
    [x - fx * hl - px * hw, y - fy * hl - py * hw],
    [x - fx * hl + px * hw, y - fy * hl + py * hw],
  ];
}

function hashId(id) {
  let h = 2166136261;
  for (let i = 0; i < id.length; i++) {
    h ^= id.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

export function createPlacementConsumer({
  scene, groundAuthority = null, groundHeight = null, data,
  colliderSink = null,
} = {}) {
  const { signs, cars, aprons, rejected } = sanitizePlacementData(data);
  const height = groundAuthority && typeof groundAuthority.height === 'function'
    ? (x, y) => groundAuthority.height(x, y)
    : typeof groundHeight === 'function' ? groundHeight : () => 0;

  const group = new THREE.Group();
  group.name = 'placement-consumer';
  const disposables = [];
  const track = o => { disposables.push(o); return o; };
  const mat = (color, extra = {}) => track(new THREE.MeshStandardMaterial({
    color, roughness: 0.92, metalness: 0, ...extra,
  }));

  // Unit box instanced with per-instance scale: length along local X, so
  // rotation.y = heading (scene (x, y) -> three (x, height, -y)).
  const boxGeo = track(new THREE.BoxGeometry(1, 1, 1));
  function instanced(geometry, material, count) {
    if (!count) return null;
    const mesh = new THREE.InstancedMesh(geometry, material, count);
    mesh.castShadow = false;
    mesh.receiveShadow = true;
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    group.add(mesh);
    return mesh;
  }
  const poleGeo = track(new THREE.CylinderGeometry(0.045, 0.045, 2.6, 6));
  const poleMesh = instanced(poleGeo, mat(0x6f7377), signs.length);
  const bladeMesh = instanced(boxGeo, mat(0x2e5d43), signs.length * 2);
  const bodyMesh = instanced(boxGeo, mat(0xffffff), cars.length);
  const cabinMesh = instanced(boxGeo, mat(0x2b3138), cars.length);
  const underMesh = instanced(boxGeo, mat(0x1e2124), cars.length);
  if (bodyMesh) {
    const c = new THREE.Color();
    cars.forEach((car, i) => {
      bodyMesh.setColorAt(i, c.setHex(CAR_COLORS[hashId(car.id) % CAR_COLORS.length]));
    });
    if (bodyMesh.instanceColor) bodyMesh.instanceColor.needsUpdate = true;
  }

  // Aprons: one merged geometry, 2 triangles each, corners seated
  // individually so the strip follows the ground across its width.
  let apronMesh = null, apronPos = null;
  if (aprons.length) {
    apronPos = new Float32Array(aprons.length * 4 * 3);
    const idx = [];
    aprons.forEach((_, i) => {
      const o = i * 4;
      idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
    });
    const geo = track(new THREE.BufferGeometry());
    geo.setAttribute('position', new THREE.BufferAttribute(apronPos, 3));
    geo.setIndex(idx);
    apronMesh = new THREE.Mesh(geo, mat(0x55565a, {
      polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
    }));
    apronMesh.receiveShadow = true;
    group.add(apronMesh);
  }

  const takenIds = new Set(); // cars the player is currently driving
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(),
    eul = new THREE.Euler(), pos = new THREE.Vector3(), scl = new THREE.Vector3();
  function setBox(mesh, i, x, y, lift, headingRad, len, hgt, wid) {
    eul.set(0, headingRad, 0);
    q.setFromEuler(eul);
    pos.set(x, height(x, y) + lift, -y);
    scl.set(len, hgt, wid);
    m4.compose(pos, q, scl);
    mesh.setMatrixAt(i, m4);
  }

  function reseat() {
    signs.forEach((s, i) => {
      const [x, y] = s.anchor;
      if (poleMesh) {
        eul.set(0, 0, 0); q.setFromEuler(eul);
        pos.set(x, height(x, y) + 1.3, -y); scl.set(1, 1, 1);
        m4.compose(pos, q, scl);
        poleMesh.setMatrixAt(i, m4);
      }
      if (bladeMesh) {
        const j = anchorOk(s.junction) ? s.junction : [x + 1, y];
        const base = Math.atan2(j[1] - y, j[0] - x) + Math.PI / 2;
        s.names.slice(0, 2).forEach((name, k) => {
          const len = Math.min(1.9, Math.max(0.9, 0.7 + name.length * 0.055));
          setBox(bladeMesh, i * 2 + k, x, y, k ? 2.08 : 2.36,
            base + k * Math.PI / 2, len, 0.22, 0.04);
        });
      }
    });
    cars.forEach((car, i) => {
      const [x, y] = car.anchor;
      const rad = car.heading_deg * Math.PI / 180;
      if (takenIds.has(car.id)) { // driven away: zero-scale, no body, no collider
        for (const mesh of [bodyMesh, cabinMesh, underMesh]) {
          if (mesh) setBox(mesh, i, x, y, 0, rad, 0, 0, 0);
        }
        return;
      }
      const fx = Math.cos(rad), fy = Math.sin(rad);
      // Body box == collider footprint (length_m x width_m).
      if (bodyMesh) setBox(bodyMesh, i, x, y, 0.42, rad, car.length_m, 0.62, car.width_m);
      if (underMesh) setBox(underMesh, i, x, y, 0.16, rad, car.length_m * 0.92, 0.24, car.width_m * 0.94);
      if (cabinMesh) {
        setBox(cabinMesh, i, x - fx * 0.2, y - fy * 0.2, 0.95, rad,
          car.length_m * 0.52, 0.5, car.width_m * 0.86);
      }
    });
    if (apronMesh) {
      aprons.forEach((a, i) => {
        const rad = a.heading_deg * Math.PI / 180;
        const fx = Math.cos(rad), fy = Math.sin(rad);
        const px = -fy * a.width_m / 2, py = fx * a.width_m / 2;
        const [x, y] = a.anchor;
        const corners = [
          [x + px, y + py], [x - px, y - py],
          [x + fx * a.length_m - px, y + fy * a.length_m - py],
          [x + fx * a.length_m + px, y + fy * a.length_m + py],
        ];
        corners.forEach(([cx, cy], k) => {
          const o = (i * 4 + k) * 3;
          apronPos[o] = cx;
          apronPos[o + 1] = height(cx, cy) + 0.03;
          apronPos[o + 2] = -cy;
        });
      });
      apronMesh.geometry.attributes.position.needsUpdate = true;
      apronMesh.geometry.computeVertexNormals();
      apronMesh.geometry.computeBoundingSphere();
    }
    for (const mesh of [poleMesh, bladeMesh, bodyMesh, cabinMesh, underMesh]) {
      if (mesh) {
        mesh.instanceMatrix.needsUpdate = true;
        mesh.computeBoundingSphere();
      }
    }
  }
  reseat();
  const unregister = groundAuthority && typeof groundAuthority.register === 'function'
    ? groundAuthority.register(() => reseat()) : null;
  if (scene) scene.add(group);

  const colliders = cars.map(car => {
    const pts = carColliderPts(car);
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
      const on = visible && !takenIds.has(c.id); // colliders = visible AND parked
      const at = colliderSink.indexOf(c);
      if (on && at < 0) colliderSink.push(c);
      if (!on && at >= 0) colliderSink.splice(at, 1);
    }
  }
  syncColliders();

  // Player entered this parked car: hide its body (zero-scale) and drop
  // its collider. releaseCar puts it back wherever the player parked it,
  // footprint collider included. Unknown ids are a no-op, never a throw.
  function takeCar(id) {
    if (!cars.some(c => c.id === id) || takenIds.has(id)) return false;
    takenIds.add(id);
    reseat();
    syncColliders();
    return true;
  }
  function releaseCar(id, x, y, headingDeg) {
    const car = cars.find(c => c.id === id);
    if (!car || !takenIds.has(id)) return false;
    car.anchor = [x, y];
    car.heading_deg = headingDeg;
    const col = colliders.find(c => c.id === id);
    if (col) {
      col.pts = carColliderPts(car);
      col.minx = Math.min(...col.pts.map(p => p[0]));
      col.maxx = Math.max(...col.pts.map(p => p[0]));
      col.miny = Math.min(...col.pts.map(p => p[1]));
      col.maxy = Math.max(...col.pts.map(p => p[1]));
    }
    takenIds.delete(id);
    reseat();
    syncColliders();
    return true;
  }

  return {
    group, colliders, rejected, cars, takeCar, releaseCar,
    isTaken: id => takenIds.has(id),
    counts: { signs: signs.length, cars: cars.length, aprons: aprons.length },
    get visible() { return visible; },
    setVisible(v) {
      visible = !!v;
      group.visible = visible;
      syncColliders(); // colliders = visible, always
    },
    reseat,
    debug() {
      return {
        counts: { signs: signs.length, cars: cars.length, aprons: aprons.length },
        rejected: rejected.length,
        colliders: colliders.length,
        collidersInSink: colliderSink
          ? colliders.filter(c => colliderSink.includes(c)).length : null,
        meshes: group.children.length, visible,
      };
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
