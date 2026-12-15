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
  const dr = mesh.geometry.drawRange;
  return [
    mesh.geometry.uuid,
    materialUuid(mesh.material),
    mesh.castShadow ? 1 : 0,
    mesh.receiveShadow ? 1 : 0,
    mesh.renderOrder,
    mesh.layers ? mesh.layers.mask : 1,
    mesh.frustumCulled ? 1 : 0,
    mesh.geometry.groups ? mesh.geometry.groups.length : 0,
    dr ? `${dr.start}:${dr.count}` : '',
  ].join('|');
}

// Collapse repeated static meshes under `root` into InstancedMesh groups.
// Returns estimates for the caller and leaves a record on root.userData so
// restoreInstancing(root) can undo the whole pass.
export function instanceRepeatedMeshes(root, opts = {}) {
  if (!root || typeof root.traverse !== 'function') {
    return { groups: 0, instanced: 0, removed: 0, before: 0, after: 0, skipped: 0, signatures: [] };
  }
  opts = opts || {};
  // A second call replaces the first pass instead of nesting two records.
  if (root.userData && root.userData[RECORD_KEY]) restoreInstancing(root);

  const minCount = Math.max(2, Number.isFinite(opts.minCount) ? opts.minCount : 2);
  const includeTransparent = opts.includeTransparent === true;

  root.updateMatrixWorld(true);
  const rootInverse = new THREE.Matrix4().copy(root.matrixWorld).invert();

  const bySignature = new Map();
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
    const key = signatureOf(object);
    let bucket = bySignature.get(key);
    if (!bucket) {
      bucket = { key, meshes: [], triangles: triangleCount(object.geometry) };
      bySignature.set(key, bucket);
    }
    // Record the original parent/index BEFORE any mesh is removed. If this is
    // read later during the removal loop, earlier siblings have already shifted
    // the array and restoreInstancing() cannot put the graph back exactly.
    bucket.meshes.push({
      mesh: object,
      parent: object.parent,
      index: object.parent ? object.parent.children.indexOf(object) : -1,
    });
  });

  const sources = [];
  const instancedMeshes = [];
  const signatures = [];
  let removed = 0;

  for (const bucket of bySignature.values()) {
    signatures.push({
      key: bucket.key,
      count: bucket.meshes.length,
      triangles: bucket.triangles * bucket.meshes.length,
    });
    if (bucket.meshes.length < minCount) continue;

    const firstEntry = bucket.meshes[0];
    const first = firstEntry.mesh;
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
      const entry = bucket.meshes[i];
      const mesh = entry.mesh;
      // `root` may itself carry a transform, so use root-local matrices. When
      // root is an untransformed scene (the usual case) these are the world
      // matrices exactly.
      local.multiplyMatrices(rootInverse, mesh.matrixWorld);
      instanced.setMatrixAt(i, local);
      sources.push({ mesh, parent: entry.parent, index: entry.index });
      if (mesh.parent) mesh.parent.remove(mesh);
      removed += 1;
    }
    instanced.instanceMatrix.needsUpdate = true;
    instanced.instanceMatrix.setUsage(THREE.StaticDrawUsage);
    instanced.computeBoundingSphere();
    instanced.updateMatrix();
    root.add(instanced);
    instancedMeshes.push(instanced);
  }

  signatures.sort((a, b) => b.triangles - a.triangles || b.count - a.count);

  root.userData = root.userData || {};
  root.userData[RECORD_KEY] = { sources, instanced: instancedMeshes };

  return {
    groups: instancedMeshes.length,
    instanced: removed,
    removed,
    before,
    after: (before - removed) + instancedMeshes.length,
    skipped,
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
