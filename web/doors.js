// Functional doors: walk-up prompt selection, hinged-leaf posing for the
// buildable base-door GLB, and splitting a merged house leaf back out of
// Paint/ink meshes so the front door swings instead of staying decorative.
//
// Pure helpers (prompt choice, node classification) run under Node tests;
// the THREE helpers take the caller's THREE, like the other web modules.

// How close (metres, to the door centre) the player must be for the
// context-Use prompt to offer Open/Close. Doors sit on a 2 m edge, so 2.4 m
// reaches from either face without stealing prompts across a room.
export const DOOR_REACH_M = 2.4;

// Open swing for the buildable door leaf, radians about its hinge. The leaf
// hinges on the +X jamb and swings toward +Z (the back/inside face), clear
// of the 2 m opening and of a player approaching from the front (-Z).
export const DOOR_OPEN_RAD = 1.85;

// Swing speed for the open/close animation, radians per second (~0.6 s for
// a full swing). Collision follows the toggled state immediately; the leaf
// catches up visually.
export const DOOR_SWING_RAD_PER_SEC = 3.2;

export function stepDoorAngle(current, target, dt) {
  const step = DOOR_SWING_RAD_PER_SEC * Math.max(0, Math.min(0.1, Number(dt) || 0));
  if (current < target) return Math.min(target, current + step);
  if (current > target) return Math.max(target, current - step);
  return target;
}

// Door contract per enterable asset (docs/DOORS_CONTRACT.md is the audit
// report). Only these assets are enterable in the current game; every other
// placed new-asset building is a solid, non-enterable footprint whose door
// is merged/texture-only and listed as such in the report — no silent
// decorative doors on enterable buildings.
export const DOOR_CONTRACTS = Object.freeze({
  'base-door': Object.freeze({
    asset: 'models/base-door/base-door.glb (+ -t2/-t3 tiers)',
    enterable: true,
    hingeSide: '+X jamb (asset x = +0.5, hinge barrels)',
    leafWidthM: 0.94, leafHeightM: 1.98, frameWidthM: 1.2, frameHeightM: 2.2,
    fittedTo: '2 x 0.3 m buildable door footprint',
    swing: 'toward +Z (inside face), clear of the opening',
    openAngleRad: DOOR_OPEN_RAD,
    prompt: 'context Use / E within 2.4 m: Open door / Close door',
    collision: 'closed blocks the 2 m edge, open clears it',
    persists: 'per site + piece cell/rot in the saved gate state',
    boardedVariant: 'none (barricade is a separate piece)',
  }),
  'base-house': Object.freeze({
    asset: 'models/base-house/base-house.glb front_door (merged Paint/ink)',
    enterable: true,
    hingeSide: 'south jamb (local z = +0.58)',
    leafWidthM: 1.16, leafHeightM: 1.9, frameWidthM: 1.32, frameHeightM: 2.18,
    fittedTo: 'authored east-wall opening, door gap y -2446.6..-2445.4',
    swing: 'outward toward the street (rotation.y to -1.15)',
    openAngleRad: 1.15,
    prompt: 'context Use / E within 2.4 m: Open front door / Close front door',
    collision: 'closed/barricaded blocks the door rect, open clears it',
    persists: 'doorOpen + barricade tier/hp in the saved house state',
    boardedVariant: 'barricade tiers 1-3 stay distinct; toggle refused while boarded',
  }),
});

// The base-door GLB is authored 1.2 m wide x 2.2 m tall x ~0.2 m thick in
// its frame (models/README.md); the buildable door footprint is the full
// 2 x 0.3 m floor edge (data/game/base_pieces.json). Fit the asset to the
// footprint so closed visual, open gap and collider all describe the same
// 2 m edge — no invisible wall beside a narrow leaf, no walk-through frame.
export const DOOR_FIT = Object.freeze({ w: 2.0, d: 0.3, assetW: 1.2, assetD: 0.2 });

// Frame nodes stay put when the door opens; every other BaseDoor_* node is
// part of the swinging leaf (planks, ledges, hinges, latch, barred window).
const DOOR_FRAME_NODES = new Set([
  'BaseDoor_Jamb_L', 'BaseDoor_Jamb_R', 'BaseDoor_Header',
  'BaseDoor_Head_Trim', 'BaseDoor_Sill',
]);

export function isDoorFrameNode(name) {
  return DOOR_FRAME_NODES.has(String(name || ''));
}

export function isDoorLeafNode(name) {
  const n = String(name || '');
  return n.startsWith('BaseDoor_') && n !== 'BaseDoor_Root' && !DOOR_FRAME_NODES.has(n);
}

/**
 * Pick the door the context-Use prompt should offer, or null.
 * candidates: [{ kind: 'piece'|'house', key, x, y, open, blocked, label }]
 * Blocked (barricaded / destroyed) doors offer no toggle: the boards are
 * the visible explanation, and the prompt must not steal Search/Swing.
 */
export function nearestDoorPrompt(player, candidates, reach = DOOR_REACH_M) {
  if (!player || !Number.isFinite(player.x) || !Number.isFinite(player.y)) return null;
  let best = null;
  let bestD = reach;
  for (const c of Array.isArray(candidates) ? candidates : []) {
    if (!c || c.blocked) continue;
    if (!Number.isFinite(c.x) || !Number.isFinite(c.y)) continue;
    const d = Math.hypot(c.x - player.x, c.y - player.y);
    if (d > bestD) continue;
    best = c;
    bestD = d;
  }
  if (!best) return null;
  const what = best.label || (best.kind === 'house' ? 'front door' : 'door');
  return {
    kind: 'door',
    label: (best.open ? 'Close ' : 'Open ') + what,
    doorKind: best.kind,
    doorKey: best.key,
    open: !!best.open,
    dist: bestD,
  };
}


// Merge same-material part meshes into one mesh each. The base-door GLB is
// authored as 38 part meshes over 12 materials; placed doors should not cost
// 38 draw calls. Geometry is baked and node offsets are translations only
// (checked by the caller); anything else is left unmerged.
function mergeByMaterial(THREE, meshes, parent, namePrefix) {
  const groups = new Map();
  for (const mesh of meshes) {
    if (!mesh || !mesh.isMesh || !mesh.geometry || Array.isArray(mesh.material)) continue;
    const sig = Object.keys(mesh.geometry.attributes).sort().join(',');
    const key = (mesh.material ? mesh.material.uuid : 'none') + '|' + sig;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(mesh);
  }
  let merged = 0;
  for (const group of groups.values()) {
    if (group.length < 2) continue;
    const first = group[0].geometry;
    const out = new THREE.BufferGeometry();
    for (const [name, attr] of Object.entries(first.attributes)) {
      const itemSize = attr.itemSize;
      let total = 0;
      for (const mesh of group) {
        const g = mesh.geometry;
        total += (g.index ? g.index.count : g.attributes.position.count) * itemSize;
      }
      const arr = new Float32Array(total);
      let at = 0;
      for (const mesh of group) {
        const g = mesh.geometry;
        const a = g.attributes[name];
        const index = g.index ? g.index.array : null;
        const count = index ? index.length : g.attributes.position.count;
        for (let i = 0; i < count; i++) {
          const vi = index ? index[i] : i;
          for (let k = 0; k < itemSize; k++) {
            let v = a.getComponent(vi, k); // denormalizes COLOR_0 etc.
            if (name === 'position') v += [mesh.position.x, mesh.position.y, mesh.position.z][k] || 0;
            arr[at++] = v;
          }
        }
      }
      out.setAttribute(name, new THREE.BufferAttribute(arr, itemSize));
    }
    const mesh = new THREE.Mesh(out, group[0].material);
    mesh.name = namePrefix + '_merged_' + merged;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    for (const old of group) if (old.parent) old.parent.remove(old);
    parent.add(mesh);
    merged++;
  }
  return merged;
}

/**
 * Pose a cloned base-door GLB template open or closed and fit it to the
 * 2 x 0.3 m footprint. Returns a wrapper Group suitable as a pieceModel
 * template (base.js clones it per placed piece). The leaf nodes are
 * reparented under a hinge pivot at the +X jamb (asset x = +0.5, where the
 * hinge barrels sit); geometry is shared with the template, only the cloned
 * node transforms move. A template with no recognisable leaf nodes is
 * returned fitted but unposed, so a drifted asset still draws closed.
 */
export function poseDoorTemplate(THREE, tpl, open) {
  if (!THREE || !tpl || typeof tpl.clone !== 'function') return null;
  const clone = tpl.clone(true);
  const leaf = [];
  clone.traverse((o) => {
    if (o && o.isMesh && isDoorLeafNode(o.name)) leaf.push(o);
  });
  const wrap = new THREE.Group();
  wrap.name = open ? 'base-door-open' : 'base-door-closed';
  wrap.add(clone);
  if (leaf.length) {
    const pivot = new THREE.Group();
    pivot.name = 'base-door-leaf-pivot';
    pivot.position.set(0.5, 0, 0);
    // Collect world-ish local offsets before reparenting: GLB leaf nodes sit
    // at the origin with baked geometry, but honour any authored offset.
    const parent = leaf[0].parent || clone;
    parent.add(pivot);
    for (const node of leaf) {
      const p = node.position.clone();
      if (node.parent) node.parent.remove(node);
      node.position.set(p.x - 0.5, p.y, p.z);
      pivot.add(node);
    }
    pivot.rotation.y = open ? DOOR_OPEN_RAD : 0;
    // Collapse part meshes by material (leaf under the pivot, frame in
    // place) so a placed door costs ~one draw per material, not per part.
    const frame = [];
    clone.traverse((o) => {
      if (o && o.isMesh && isDoorFrameNode(o.name)) frame.push(o);
    });
    if (frame.length) mergeByMaterial(THREE, frame, frame[0].parent || clone, 'base-door-frame');
    mergeByMaterial(THREE, leaf, pivot, 'base-door-leaf');
    wrap.userData.rswDoorLeafCount = leaf.length;
    wrap.userData.rswDoorPivot = pivot;
  }
  wrap.scale.set(DOOR_FIT.w / DOOR_FIT.assetW, 1, DOOR_FIT.d / DOOR_FIT.assetD);
  return wrap;
}

/**
 * Split triangles whose centroid falls inside `box` out of merged meshes
 * (e.g. BaseHouse_Paint / BaseHouse_ink, where the front-door leaf is baked
 * into the whole-house mesh) into new meshes under a hinge pivot, leaving
 * the remainder in place. This is what lets a merged-asset door actually
 * swing: the extracted leaf rotates, the frame/wall triangles stay.
 *
 * meshes: live Mesh objects already cloned for this instance (their
 * geometry is replaced, never the shared template geometry).
 * box: { x0, x1, y0, y1, z0, z1 } in the meshes' local frame.
 * pivotAt: [x, y, z] hinge position in the same frame.
 * Returns { pivot, extracted } or null when nothing matched.
 */
export function splitMergedLeaf(THREE, meshes, box, pivotAt, pivotName = 'door-leaf-pivot') {
  if (!THREE || !Array.isArray(meshes) || !box || !pivotAt) return null;
  const pivot = new THREE.Group();
  pivot.name = pivotName;
  pivot.position.set(pivotAt[0], pivotAt[1], pivotAt[2]);
  let extracted = 0;
  for (const mesh of meshes) {
    if (!mesh || !mesh.isMesh || !mesh.geometry) continue;
    const geo = mesh.geometry;
    const pos = geo.attributes && geo.attributes.position;
    if (!pos) continue;
    const index = geo.index ? geo.index.array : null;
    const triCount = Math.floor((index ? index.length : pos.count) / 3);
    const keep = [];
    const take = [];
    for (let t = 0; t < triCount; t++) {
      const a = index ? index[t * 3] : t * 3;
      const b = index ? index[t * 3 + 1] : t * 3 + 1;
      const c = index ? index[t * 3 + 2] : t * 3 + 2;
      const cx = (pos.getX(a) + pos.getX(b) + pos.getX(c)) / 3;
      const cy = (pos.getY(a) + pos.getY(b) + pos.getY(c)) / 3;
      const cz = (pos.getZ(a) + pos.getZ(b) + pos.getZ(c)) / 3;
      const inside = cx >= box.x0 && cx <= box.x1
        && cy >= box.y0 && cy <= box.y1
        && cz >= box.z0 && cz <= box.z1;
      (inside ? take : keep).push(a, b, c);
    }
    if (!take.length) continue;
    const build = (indices, offset) => {
      const out = new THREE.BufferGeometry();
      for (const [name, attr] of Object.entries(geo.attributes)) {
        const itemSize = attr.itemSize;
        const arr = new Float32Array(indices.length * itemSize);
        for (let i = 0; i < indices.length; i++) {
          for (let k = 0; k < itemSize; k++) {
            let v = attr.getComponent(indices[i], k); // denormalizes COLOR_0 etc.
            if (offset && name === 'position') v -= offset[k];
            arr[i * itemSize + k] = v;
          }
        }
        out.setAttribute(name, new THREE.BufferAttribute(arr, itemSize));
      }
      return out;
    };
    const leafMesh = new THREE.Mesh(build(take, pivotAt), mesh.material);
    leafMesh.name = (mesh.name || 'merged') + '_door_leaf';
    leafMesh.castShadow = true;
    leafMesh.receiveShadow = true;
    pivot.add(leafMesh);
    mesh.geometry = build(keep, null);
    extracted += take.length / 3;
  }
  if (!extracted) return null;
  pivot.userData.rswExtractedTris = extracted;
  return { pivot, extracted };
}
