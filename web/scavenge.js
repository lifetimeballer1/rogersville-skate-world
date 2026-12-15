// Scavenging for the Rogersville survival start.
//
// Two jobs, both self-contained:
//   planRouteNodes()  - place loot nodes on the road shoulder along the ride
//                       into town (within 2 m of the road, never under it).
//   createScavenge()  - draw the nodes with amber beacons, run the quick
//                       one-tap search and roll rarity loot (web/loot_places.js).
//
// No DOM, no game state, no save storage: the caller passes the scene, the
// ground sampler and the nodes, and reads back a plain inventory. Map
// coordinates are (x, y) in metres with +y north; three.js uses (x, z, -y).

import * as THREE from 'three';
import { rollLoot } from './loot_places.js';

export const LOOT_KINDS = ['crate', 'fridge', 'toolbox', 'duffel', 'fuelcan'];

const KIND_LABEL = {
  crate: 'crate',
  fridge: 'fridge',
  toolbox: 'toolbox',
  duffel: 'duffel',
  fuelcan: 'fuel can',
};

// [width, height, depth] per kind, in metres. The fuel can is a cylinder.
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

const INVENTORY_KEYS = ['scrap', 'wood', 'food', 'water', 'meds', 'fuel', 'parts'];
const SEARCH_SECONDS = 0.4; // design: one tap, 0.4 s ring
const SURFACE_LIFT_M = 0.06; // above ground and above the road ribbon (+0.02)
const NODE_REACH_M = 6;        // reach to start a search (was 2.5: too tight)
const SEARCH_KEEP_M = 14;      // a started search may finish within this leash
const PROMPT_REACH_M = 9.0;    // show the prompt well before the node
const MAX_CALLS = 6;

// ------------------------------------------------------------ small maths --

function pointSegDist(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const l2 = dx * dx + dy * dy || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l2));
  const qx = ax + dx * t, qy = ay + dy * t;
  return { d: Math.hypot(px - qx, py - qy), t, qx, qy };
}

function segSegDist(a, b, c, d) {
  // Proper crossing: distance zero.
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
 * Plan nodes along the segment from -> to, in route order. With roads given,
 * each node sits 2 m from the road centreline (on the pavement or at the
 * edge), never in a building and never under the road. Without roads it
 * falls back to searchable buildings and roadside spots.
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

  // Road-aware placement: the survival route follows US-72, so put each node
  // 2 m from the road centreline. The old building rule put nodes 6 m off a
  // wall, which left 3 of 10 nodes 23 m off the road. Never place inside a
  // building footprint.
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
    // 6 m out from the wall puts the node on the shoulder. If the building is
    // too close to the centreline for that, skip it: never place on the road.
    if (away - 6 < 8.5) continue;
    const offset = 6;
    const nx = wall.x + (roadX - wall.x) / away * offset;
    const ny = wall.y + (roadY - wall.y) / away * offset;
    candidates.push({ t, x: nx, y: ny });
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

  // Not enough buildings: fill the route with roadside nodes, alternating sides.
  if (out.length < limit) {
    const side = [1, -1];
    let k = 0;
    for (let along = Math.min(gap, segLen * 0.2); along < segLen * 0.9 && out.length < limit; along += gap) {
      const t = along / segLen;
      const px = a[0] + ux * along;
      const py = a[1] + uy * along;
      const nx = -uy * 9.5 * side[k % 2];
      const ny = ux * 9.5 * side[k % 2];
      const x = px + nx, y = py + ny;
      if (out.some(p => Math.hypot(p.x - x, p.y - y) < gap * 0.75)) continue;
      out.push({ x, y });
      k += 1;
    }
  }

  // Travel order == list order: fills above were appended after the sorted
  // building candidates, so re-sort by along-route projection before the
  // kind/index assignment in the map below (pacing audit R3).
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


/**
 * Draw and run the searchable nodes. One InstancedMesh per kind plus one
 * progress ring: six draw calls at most.
 */
export function createScavenge(options = {}) {
  const { scene, groundHeight, nodes, onPrompt } = options || {};
  if (!scene) throw new Error('createScavenge needs a scene');
  const heightAt = typeof groundHeight === 'function' ? groundHeight : () => 0;
  const surfaceLift = Number.isFinite(options.surfaceLift) ? Math.max(0, options.surfaceLift) : SURFACE_LIFT_M;
  const searchSeconds = Number.isFinite(options.searchSeconds) && options.searchSeconds > 0
    ? options.searchSeconds : SEARCH_SECONDS;
  const groundZ = (x, y) => {
    try {
      const z = heightAt(x, y);
      return Number.isFinite(z) ? z : 0;
    } catch (e) { return 0; }
  };
  // Keep the original input index so saved empty-node indices stay stable even
  // if a malformed node is filtered out.
  const list = [];
  (Array.isArray(nodes) ? nodes : []).forEach((n, i) => {
    const x = Number(n && n.x), y = Number(n && n.y);
    if (!Number.isFinite(x) || !Number.isFinite(y)) return;
    list.push({
      x, y,
      kind: n && LOOT_KINDS.includes(n.kind) ? n.kind : wrappingText(LOOT_KINDS, i),
      index: i,
      empty: false,
    });
  });

  const inv = emptyInventory();
  const group = new THREE.Group();
  group.name = 'scavenge-nodes';
  scene.add(group);

  const meshes = [];
  const byKind = new Map();
  for (const kind of LOOT_KINDS) byKind.set(kind, []);
  for (const n of list) byKind.get(n.kind).push(n);
  // Optional new-model templates (options.models[kind] = Object3D scene from
  // models/<id>/<id>.glb). A kind with a model draws clones at the node spots;
  // the other kinds keep the old InstancedMesh boxes/cylinders.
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
        const clone = tpl.clone(true);
        const z = groundZ(n.x, n.y);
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
      const z = groundZ(n.x, n.y);
      matrix.makeTranslation(n.x, z + h / 2 + surfaceLift, -n.y);
      mesh.setMatrixAt(i, matrix);
      colour.copy(n.empty ? dark : base);
      mesh.setColorAt(i, colour);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    // Instance matrices move the nodes far from the group origin; without this
    // the default geometry bounds would frustum-cull the whole batch.
    mesh.computeBoundingSphere();
    group.add(mesh);
    meshes.push({ kind, mesh, bucket, base, dark, geo, h });
  }

  // Beacons: one amber beam and one floating diamond per node, so a crate is
  // visible from far down US-72. Two instanced draw calls for all nodes.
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
  function setBeacon(node) {
    const i = list.indexOf(node);
    if (i < 0) return;
    if (node.empty) {
      beaconMatrix.makeScale(0, 0, 0);
      beaconBeams.setMatrixAt(i, beaconMatrix);
      beaconDias.setMatrixAt(i, beaconMatrix);
    } else {
      const z = groundZ(node.x, node.y);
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

  // Progress arc: a flat ring above the node being searched.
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

  let active = null;       // node being searched (within NODE_REACH_M)
  let promptNode = null;   // node shown in the prompt (within PROMPT_REACH_M)
  let channel = 0;
  let lastPrompt = '';
  let ringNode = -1;
  let autoSearch = false; // one-tap channel runs without holding Use
  let pendingFound = null; // last rarity result, consumed by the HUD toast

  function promptTextFor(node) {
    return node ? 'Search the ' + (KIND_LABEL[node.kind] || node.kind) : null;
  }

  function emitPrompt() {
    const text = promptTextFor(promptNode);
    if (text === lastPrompt) return;
    lastPrompt = text;
    if (typeof onPrompt === 'function') onPrompt(text);
  }

  function repaint(node) {
    setBeacon(node);
    // New-model clone: an emptied node swaps to a flat dark material; the
    // original authored materials are kept per mesh and restored on reset.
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

  function nearestNode(player, reach = NODE_REACH_M) {
    if (!player) return null;
    let best = null, bestD = reach;
    for (const n of list) {
      if (n.empty) continue;
      const d = Math.hypot(n.x - player.x, n.y - player.y);
      if (d <= bestD) { bestD = d; best = n; }
    }
    return best;
  }

  function placeRing(node) {
    if (!node) { ring.visible = false; return; }
    const z = groundZ(node.x, node.y);
    ring.position.set(node.x, z + surfaceLift + 1.95, -node.y);
    ring.visible = true;
  }

  function updateRing(progress01) {
    const segs = 32;
    const n = Math.max(0, Math.min(segs, Math.floor(progress01 * segs)));
    ringGeo.setDrawRange(0, n * 6);
    ring.visible = n > 0;
  }

  // Re-seat every node on the current ground/road surface. The baked ground
  // grid can arrive after initSurvival; without this the nodes would keep the
  // old DEM height and could sit under the road ribbon on reload.
  function refreshGround() {
    for (const n of list) {
      if (n._clone) n._clone.position.set(n.x, groundZ(n.x, n.y) + surfaceLift, -n.y);
    }
    const m = new THREE.Matrix4();
    for (const entry of meshes) {
      entry.bucket.forEach((n, i) => {
        m.makeTranslation(n.x, groundZ(n.x, n.y) + entry.h / 2 + surfaceLift, -n.y);
        entry.mesh.setMatrixAt(i, m);
      });
      entry.mesh.instanceMatrix.needsUpdate = true;
      entry.mesh.computeBoundingSphere();
    }
    if (active && ring.visible) placeRing(active);
    for (const n of list) setBeacon(n);
  }

  function complete(node) {
    if (!node || node.empty) return false;
    const found = rollLoot(node.kind, Math.random);
    node.empty = true;
    for (const [k, n] of Object.entries(found.bundle)) inv[k] = (inv[k] || 0) + n;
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
    if (!autoSearch) channel = 0;
    autoSearch = true;
    if (ringNode !== active.index) {
      ringNode = active.index;
      placeRing(active);
    }
    updateRing(Math.max(0.001, channel / searchSeconds));
    return true;
  }

  function cancelTap() {
    autoSearch = false;
    channel = 0;
    ring.visible = false;
  }

  function update(dt, player, interactHeld) {
    const near = nearestNode(player);
    const shown = nearestNode(player, PROMPT_REACH_M);
    if (shown !== promptNode) {
      promptNode = shown;
      emitPrompt();
    }
    // A one-tap or held search that has started keeps its target while the
    // rider rolls on, so a 0.4 s search lands at 8 m/s without stopping dead.
    const kept = active && !active.empty && (autoSearch
      || (interactHeld && channel > 0 && Math.hypot(active.x - player.x, active.y - player.y) <= SEARCH_KEEP_M));
    const keep = kept;
    if (!keep && near !== active) {
      active = near;
      channel = 0;
      autoSearch = false;
      ringNode = -1; // forget any old ring position after a node change
      ring.visible = false;
    }
    if (!active) {
      ring.visible = false;
      return;
    }
    if (interactHeld || autoSearch) {
      channel = Math.min(searchSeconds, channel + Math.max(0, dt));
      if (ringNode !== active.index) {
        ringNode = active.index;
        placeRing(active);
      }
      updateRing(channel / searchSeconds);
      if (channel >= searchSeconds) complete(active);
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
    nodes: () => list.map((n) => ({ x: n.x, y: n.y, kind: n.kind, index: n.index, empty: n.empty })),
    promptText: () => promptTextFor(promptNode),
    nearby: () => active,
    interactNow,
    consume,
    tap,
    cancelTap,
    isSearching: () => autoSearch,
    searchSeconds: () => searchSeconds,
    takeFound() {
      const f = pendingFound;
      pendingFound = null;
      return f;
    },
    inventory: () => ({ ...inv }),
    haulWeight: () => INVENTORY_KEYS.reduce((sum, k) => sum + (inv[k] || 0), 0),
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
          inv[k] = Number.isFinite(v) && v > 0 ? v : 0;
        }
      }
      const empties = new Set(Array.isArray(data && data.empty) ? data.empty : []);
      for (const n of list) {
        n.empty = empties.has(n.index);
        repaint(n);
      }
      active = null;
      promptNode = null;
      channel = 0;
      autoSearch = false;
      pendingFound = null;
      ringNode = -1;
      ring.visible = false;
      emitPrompt();
    },
    reset() {
      for (const k of INVENTORY_KEYS) inv[k] = 0;
      for (const n of list) { n.empty = false; repaint(n); }
      active = null;
      promptNode = null;
      channel = 0;
      autoSearch = false;
      pendingFound = null;
      ringNode = -1;
      ring.visible = false;
      emitPrompt();
    },
    get drawCalls() {
      // +2 for the beacon beams and diamonds.
      if (modelNodes.size) return meshes.length + modelNodes.size + 3;
      return Math.min(MAX_CALLS + 2, meshes.length + 3);
    },
  };
  return api;
}
