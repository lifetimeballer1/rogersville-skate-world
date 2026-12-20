// Runtime instancing for the heavy Rogersville GLB.
//
// The shipped map is thousands of separate mesh nodes; five repeated meshes
// cover most of them. This helper collapses static meshes that share one
// geometry and one material into a single InstancedMesh, keeping every
// source mesh's world transform. Nothing is disposed, so restoreInstancing()
// puts the original scene graph back exactly.
//
// It is deliberately conservative: skinned meshes, points, lines, sprites,
// morph targets, invisible nodes and transparent materials are left alone.
// A source mesh is only removed when at least `minCount` meshes share its
// full signature (geometry, material set, shadow flags, render order, layers,
// frustum culling). Look and draw order are preserved, not approximated.
//
// Optional cell bucketing (opts.cellSize metres, or opts.cellTiles for the
// 3x3 chunk-tile edges from tools/chunk_glb.py) splits each signature group
// per spatial cell under an `instanced-cell-<i>-<j>` Group, so each
// InstancedMesh frustum-culls on its own cell instead of one whole-world
// bounding sphere. Default (no cell opts) is the legacy global grouping.
//
// Mixed cells: opts.denseCellSize (metres) + opts.denseMinCount (global
// per-signature mesh count, default 300) bucket heavy signatures (the
// thousands-of-trees templates) at the finer dense size while everything
// else keeps opts.cellSize. Whole-cell submission of a 150 m cell full of
// trees is the dominant overdraw in corridor views; finer cells on just
// those signatures cut the waste without multiplying small-prop groups.

import * as THREE from 'three';

const RECORD_KEY = '__rswInstancing';

function materialUuid(material) {
  if (!material) return 'none';
  if (Array.isArray(material)) {
    return material.map(m => (m && m.uuid) || 'none').join('+');
  }
  return material.uuid;
}

function materialsOf(mesh) {
  if (!mesh.material) return [];
  return Array.isArray(mesh.material) ? mesh.material : [mesh.material];
}

function hasTransparentMaterial(mesh) {
  return materialsOf(mesh).some(m => m && (m.transparent === true
    || (typeof m.opacity === 'number' && m.opacity < 1)));
}

function isStaticMesh(object) {
  if (!object || object.isMesh !== true) return false;
  if (object.isSkinnedMesh || object.isInstancedMesh) return false;
  if (object.isPoints || object.isLine || object.isSprite) return false;
  // Morph targets are animated per vertex, so they are not static.
  const geometry = object.geometry;
  if (geometry && geometry.morphAttributes
      && Object.keys(geometry.morphAttributes).length > 0) return false;
  return true;
}

function triangleCount(geometry) {
  if (!geometry) return 0;
  if (geometry.index) return Math.floor(geometry.index.count / 3);
  const pos = geometry.getAttribute && geometry.getAttribute('position');
  return pos ? Math.floor(pos.count / 3) : 0;
}

function signatureOf(mesh) {
  return [
    mesh.geometry.uuid,
    materialUuid(mesh.material),
    mesh.castShadow ? 1 : 0,
    mesh.receiveShadow ? 1 : 0,
    mesh.renderOrder,
    mesh.layers ? mesh.layers.mask : 1,
    mesh.frustumCulled ? 1 : 0,
    mesh.geometry.groups ? mesh.geometry.groups.length : 0,
  ].join('|');
}

// Chunk-tile edges in gltf/three XZ, identical to tools/chunk_glb.py.
const TILE_X_EDGES = [-712.0, 1558.67, 3829.33, 6100.0];
const TILE_Z_EDGES = [-4500.0, -1829.33, 841.33, 3512.0];

function tileIndex(v, edges) {
  return Math.min(edges.length - 2, Math.max(0, edges.reduce((n, e, i) => (i > 0 && v >= e ? i : n), 0)));
}

function cellKeyOf(object, cell) {
  if (!cell) return null;
  const e = object.matrixWorld.elements;
  if (cell.tiles) return 't' + tileIndex(e[12], TILE_X_EDGES) + tileIndex(e[14], TILE_Z_EDGES);
  return Math.floor(e[12] / cell.size) + ',' + Math.floor(e[14] / cell.size);
}

// Collapse repeated static meshes under `root` into InstancedMesh groups.
// Returns estimates for the caller and leaves a record on root.userData so
// restoreInstancing(root) can undo the whole pass.
export function instanceRepeatedMeshes(root, opts = {}) {
  if (!root || typeof root.traverse !== 'function') {
    return { groups: 0, instanced: 0, removed: 0, before: 0, after: 0, skipped: 0, cells: 0, signatures: [] };
  }
  // A second call replaces the first pass instead of nesting two records.
  if (root.userData && root.userData[RECORD_KEY]) restoreInstancing(root);

  const minCount = Math.max(2, Number.isFinite(opts.minCount) ? opts.minCount : 2);
  const includeTransparent = opts.includeTransparent === true;
  const cell = opts.cellTiles === true
    ? { tiles: true }
    : (Number.isFinite(opts.cellSize) && opts.cellSize > 0 ? { size: opts.cellSize } : null);
  const denseSize = Number.isFinite(opts.denseCellSize) && opts.denseCellSize > 0 ? opts.denseCellSize : 0;
  const denseMinCount = Math.max(2, Number.isFinite(opts.denseMinCount) ? opts.denseMinCount : 300);

  root.updateMatrixWorld(true);
  const rootInverse = new THREE.Matrix4().copy(root.matrixWorld).invert();

  // Phase 1: collect meshes per signature. Cell bucketing happens in
  // phase 2 so a signature's global count can pick its cell size
  // (denseCellSize for heavy signatures, cellSize for the rest).
  const bySig = new Map();
  let before = 0;
  let skipped = 0;

  root.traverse(object => {
    if (!isStaticMesh(object)) {
      // Count only actual scene objects that are not static mesh candidates.
      if (object && object.isObject3D
          && (object.isMesh || object.isPoints || object.isLine || object.isSprite)) {
        skipped += 1;
      }
      return;
    }
    if (object.visible !== true) { skipped += 1; return; }
    if (!includeTransparent && hasTransparentMaterial(object)) { skipped += 1; return; }

    before += 1;
    const sig = signatureOf(object);
    let entry = bySig.get(sig);
    if (!entry) {
      entry = { sig, meshes: [], triangles: triangleCount(object.geometry) };
      bySig.set(sig, entry);
    }
    // Record the original parent/index BEFORE any mesh is removed. If this is
    // read later during the removal loop, earlier siblings have already shifted
    // the array and restoreInstancing() cannot put the graph back exactly.
    entry.meshes.push({
      mesh: object,
      parent: object.parent,
      index: object.parent ? object.parent.children.indexOf(object) : -1,
    });
  });

  // Phase 2: bucket each signature's meshes into (cell) groups.
  const bySignature = new Map();
  let denseSignatures = 0;
  for (const entry of bySig.values()) {
    const dense = denseSize > 0 && cell && !cell.tiles && entry.meshes.length >= denseMinCount;
    if (dense) denseSignatures += 1;
    const useCell = dense ? { size: denseSize } : cell;
    for (const item of entry.meshes) {
      const mesh = item.mesh;
      const cellKey = cellKeyOf(mesh, useCell);
      const key = cellKey ? entry.sig + '|' + (dense ? 'd' : '') + cellKey : entry.sig;
      let bucket = bySignature.get(key);
      if (!bucket) {
        bucket = { key, sig: entry.sig, cellKey: (dense ? 'd' : '') + (cellKey || ''), meshes: [], triangles: entry.triangles };
        bySignature.set(key, bucket);
      }
      bucket.meshes.push(item);
    }
  }

  const sources = [];
  const instancedMeshes = [];
  const cellGroups = new Map();
  const sigAgg = new Map();
  let removed = 0;

  for (const bucket of bySignature.values()) {
    let agg = sigAgg.get(bucket.sig);
    if (!agg) {
      agg = { key: bucket.sig, count: 0, triangles: 0 };
      sigAgg.set(bucket.sig, agg);
    }
    agg.count += bucket.meshes.length;
    agg.triangles += bucket.triangles * bucket.meshes.length;
    if (bucket.meshes.length < minCount) continue;

    const firstItem = bucket.meshes[0];
    const first = firstItem.mesh;
    const instanced = new THREE.InstancedMesh(first.geometry, first.material, bucket.meshes.length);
    instanced.name = 'instanced:' + (first.geometry.name || 'geometry') + ':' + instancedMeshes.length;
    instanced.castShadow = first.castShadow;
    instanced.receiveShadow = first.receiveShadow;
    instanced.renderOrder = first.renderOrder;
    instanced.layers.mask = first.layers.mask;
    instanced.frustumCulled = first.frustumCulled;
    instanced.matrixAutoUpdate = false;

    const local = new THREE.Matrix4();
    for (let i = 0; i < bucket.meshes.length; i++) {
      const item = bucket.meshes[i];
      const mesh = item.mesh;
      // `root` may itself carry a transform, so use root-local matrices. When
      // root is an untransformed scene (the usual case) these are the world
      // matrices exactly.
      local.multiplyMatrices(rootInverse, mesh.matrixWorld);
      instanced.setMatrixAt(i, local);
      sources.push(item);
      if (mesh.parent) mesh.parent.remove(mesh);
      removed += 1;
    }
    instanced.instanceMatrix.needsUpdate = true;
    instanced.instanceMatrix.setUsage(THREE.StaticDrawUsage);
    instanced.computeBoundingSphere();
    instanced.updateMatrix();
    instanced.matrixWorldNeedsUpdate = true;
    let parent = root;
    if (bucket.cellKey) {
      parent = cellGroups.get(bucket.cellKey);
      if (!parent) {
        parent = new THREE.Group();
        parent.name = 'instanced-cell-' + bucket.cellKey.replace(',', '-');
        parent.matrixAutoUpdate = false;
        root.add(parent);
        cellGroups.set(bucket.cellKey, parent);
      }
    }
    parent.add(instanced);
    instancedMeshes.push(instanced);
  }

  const signatures = [...sigAgg.values()];
  signatures.sort((a, b) => b.triangles - a.triangles || b.count - a.count);

  root.userData = root.userData || {};
  root.userData[RECORD_KEY] = { sources, instanced: instancedMeshes, cells: [...cellGroups.values()] };

  return {
    groups: instancedMeshes.length,
    instanced: removed,
    removed,
    before,
    after: (before - removed) + instancedMeshes.length,
    skipped,
    cells: cellGroups.size,
    denseSignatures,
    signatures: signatures.slice(0, 10),
  };
}

// Undo one instanceRepeatedMeshes pass, restoring the exact parents and child
// order. Returns false when root carries no record.
export function restoreInstancing(root) {
  if (!root || !root.userData || !root.userData[RECORD_KEY]) return false;
  const record = root.userData[RECORD_KEY];

  for (const instanced of record.instanced) {
    if (instanced.parent) instanced.parent.remove(instanced);
    // The geometry and material belong to the sources: only release the
    // instance matrix buffer this helper created.
    if (typeof instanced.dispose === 'function') instanced.dispose();
  }

  for (const cellGroup of record.cells || []) {
    if (cellGroup.parent) cellGroup.parent.remove(cellGroup);
  }

  // Restore per parent, in original index order, so sibling order is exact
  // even when buckets were created in a different order than the scene graph.
  const byParent = new Map();
  for (const source of record.sources) {
    if (!source || !source.parent) continue;
    let list = byParent.get(source.parent);
    if (!list) { list = []; byParent.set(source.parent, list); }
    list.push(source);
  }
  for (const [parent, list] of byParent) {
    list.sort((a, b) => a.index - b.index);
    for (const source of list) {
      const { mesh, index } = source;
      parent.add(mesh);
      const at = parent.children.indexOf(mesh);
      if (at !== -1) parent.children.splice(at, 1);
      const target = index >= 0 ? Math.min(index, parent.children.length) : parent.children.length;
      parent.children.splice(target, 0, mesh);
    }
    parent.updateMatrixWorld(true);
  }

  delete root.userData[RECORD_KEY];
  if (root.updateMatrixWorld) root.updateMatrixWorld(true);
  return true;
}
