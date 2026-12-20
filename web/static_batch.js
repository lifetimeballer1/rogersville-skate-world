// Per-chunk static geometry batching for the web town.
//
// Mobile WebGL spends more on draw-call submission than on triangles.
// Repeated buildings already instance; leftover unique meshes (procedural
// town, parked-car clones, Blender-map leftovers) still submit one draw
// each. This helper bakes static meshes that share a material into one
// BufferGeometry per 80 m cell, converting to non-indexed buffers and
// promoting attributes to Float32 so mixed GLB encodings still merge.
//
// Skinned, instanced, transparent, morphed, and invisible meshes stay
// untouched. Source meshes are hidden rather than disposed so a restore
// path can put them back.

import * as THREE from './three.module.js';
import { mergeTemplateMeshes } from './layout_visual_consumer.js';

const RECORD_KEY = '__rswStaticBatch';

function materialsOf(mesh) {
  if (!mesh.material) return [];
  return Array.isArray(mesh.material) ? mesh.material : [mesh.material];
}

function materialKey(mesh) {
  const mats = materialsOf(mesh);
  if (!mats.length) return 'none';
  return mats.map(m => (m && m.uuid) || 'none').join('+');
}

function isBatchable(mesh, includeTransparent) {
  if (!mesh || mesh.isMesh !== true) return false;
  if (mesh.isSkinnedMesh || mesh.isInstancedMesh) return false;
  if (mesh.isPoints || mesh.isLine || mesh.isSprite) return false;
  if (mesh.visible === false) return false;
  if (!mesh.geometry || !mesh.geometry.getAttribute('position')) return false;
  if (Array.isArray(mesh.material)) return false;
  const geo = mesh.geometry;
  if (geo.morphAttributes && Object.keys(geo.morphAttributes).length) return false;
  if (!includeTransparent) {
    const mats = materialsOf(mesh);
    if (mats.some(m => m && (m.transparent === true || (typeof m.opacity === 'number' && m.opacity < 1)))) {
      return false;
    }
  }
  return true;
}

function attrSignature(geo) {
  const names = Object.keys(geo.attributes).sort();
  return names.map(n => {
    const a = geo.getAttribute(n);
    return n + ':' + a.itemSize;
  }).join(',');
}

function toNonIndexedFloat(geo) {
  // toNonIndexed()/clone() already return a unique buffer, so baking the
  // world matrix later cannot mutate a shared town geometry.
  const src = geo.index ? geo.toNonIndexed() : geo.clone();
  for (const name of Object.keys(src.attributes)) {
    const attr = src.getAttribute(name);
    if (!attr) continue;
    if (attr.array instanceof Float32Array && !attr.normalized) continue;
    const itemSize = attr.itemSize;
    const out = new Float32Array(attr.count * itemSize);
    if (attr.array && attr.array.length === out.length && !attr.normalized
        && attr.array.BYTES_PER_ELEMENT === 4) {
      out.set(attr.array);
    } else {
      for (let i = 0; i < attr.count; i++) {
        for (let k = 0; k < itemSize; k++) out[i * itemSize + k] = attr.getComponent(i, k);
      }
    }
    src.setAttribute(name, new THREE.BufferAttribute(out, itemSize));
  }
  return src;
}

function releaseHiddenSourceGpu(mesh) {
  // Hidden sources stay in the graph so restoreStaticBatch can show them
  // again. Dropping the GPU copy frees phone VRAM; CPU arrays remain and
  // three.js re-uploads if the mesh is shown later.
  if (mesh && mesh.geometry && typeof mesh.geometry.dispose === 'function') {
    mesh.geometry.dispose();
  }
}

function mergePrepared(geos) {
  if (!geos.length) return null;
  if (geos.length === 1) return geos[0];
  const names = Object.keys(geos[0].attributes);
  let vertTotal = 0;
  for (const geo of geos) vertTotal += geo.getAttribute('position').count;
  const out = new THREE.BufferGeometry();
  for (const name of names) {
    const itemSize = geos[0].getAttribute(name).itemSize;
    const array = new Float32Array(vertTotal * itemSize);
    let offset = 0;
    for (const geo of geos) {
      const attr = geo.getAttribute(name);
      array.set(attr.array, offset);
      offset += attr.count * itemSize;
    }
    out.setAttribute(name, new THREE.BufferAttribute(array, itemSize));
  }
  out.computeBoundingBox();
  out.computeBoundingSphere();
  return out;
}

function cellKeyOf(mesh, cellSize) {
  if (!(cellSize > 0)) return 'all';
  const e = mesh.matrixWorld.elements;
  const x = e[12], z = e[14];
  return Math.floor(x / cellSize) + ',' + Math.floor(-z / cellSize);
}

export function batchStaticMeshes(root, opts = {}) {
  if (!root || typeof root.traverse !== 'function') {
    return { batches: 0, merged: 0, skipped: 0, before: 0, after: 0 };
  }
  if (root.userData && root.userData[RECORD_KEY]) restoreStaticBatch(root);

  const cellSize = Number.isFinite(opts.cellSize) ? opts.cellSize : 80;
  const includeTransparent = opts.includeTransparent === true;
  const minCount = Math.max(2, Number.isFinite(opts.minCount) ? opts.minCount : 2);
  const skip = typeof opts.skip === 'function' ? opts.skip : null;

  root.updateMatrixWorld(true);
  const buckets = new Map();
  let before = 0, skipped = 0;
  const sources = [];

  root.traverse(obj => {
    if (!obj || obj === root) return;
    if (!(obj.isMesh || obj.isInstancedMesh || obj.isPoints || obj.isLine || obj.isSprite)) return;
    if (skip && skip(obj)) { skipped++; return; }
    if (!isBatchable(obj, includeTransparent)) { skipped++; return; }
    before++;
    const key = cellKeyOf(obj, cellSize) + '|' + materialKey(obj) + '|'
      + (obj.castShadow ? 1 : 0) + (obj.receiveShadow ? 1 : 0) + '|'
      + (obj.renderOrder || 0);
    let bucket = buckets.get(key);
    if (!bucket) {
      bucket = { key, meshes: [], material: obj.material, castShadow: obj.castShadow,
        receiveShadow: obj.receiveShadow, renderOrder: obj.renderOrder || 0 };
      buckets.set(key, bucket);
    }
    bucket.meshes.push(obj);
  });

  const batches = [];
  let merged = 0;
  const parent = opts.parent || root;
  for (const bucket of buckets.values()) {
    if (bucket.meshes.length < minCount) continue;
    const bySig = new Map();
    for (const mesh of bucket.meshes) {
      const baked = toNonIndexedFloat(mesh.geometry);
      baked.applyMatrix4(mesh.matrixWorld);
      const sig = attrSignature(baked);
      if (!bySig.has(sig)) bySig.set(sig, []);
      bySig.get(sig).push({ mesh, geo: baked });
    }
    for (const group of bySig.values()) {
      if (group.length < minCount) {
        for (const item of group) item.geo.dispose();
        continue;
      }
      const geos = group.map(g => g.geo);
      const geometry = mergePrepared(geos);
      for (const geo of geos) {
        if (geo !== geometry) geo.dispose();
      }
      if (!geometry) continue;
      const mesh = new THREE.Mesh(geometry, bucket.material);
      mesh.name = 'static-batch:' + bucket.key;
      mesh.castShadow = bucket.castShadow;
      mesh.receiveShadow = bucket.receiveShadow;
      mesh.renderOrder = bucket.renderOrder;
      mesh.matrixAutoUpdate = false;
      mesh.frustumCulled = true;
      mesh.updateMatrix();
      parent.add(mesh);
      batches.push(mesh);
      for (const item of group) {
        sources.push({ mesh: item.mesh, visible: item.mesh.visible });
        item.mesh.visible = false;
        releaseHiddenSourceGpu(item.mesh);
        merged++;
      }
    }
  }

  root.userData = root.userData || {};
  root.userData[RECORD_KEY] = { sources, batches };
  return {
    batches: batches.length,
    merged,
    skipped,
    before,
    after: (before - merged) + batches.length,
  };
}

// Collapse one cloned GLB (building override, loot prop, scatter prop)
// into one mesh per material. Local transforms are baked so the clone's
// pose stays intact. Skinned or animated roots are left alone.
export function collapseStaticClone(root, opts = {}) {
  if (!root || typeof root.traverse !== 'function') return root;
  let blocked = false;
  let meshCount = 0;
  root.traverse(obj => {
    if (!obj || obj === root) return;
    if (obj.isSkinnedMesh || obj.isInstancedMesh || (obj.morphTargetInfluences && obj.morphTargetInfluences.length)) {
      blocked = true;
    }
    if (obj.isMesh) meshCount++;
  });
  if (blocked || meshCount < 2) return root;

  const merged = mergeTemplateMeshes(root);
  if (!merged || !merged.parts.length || merged.parts.length >= meshCount) return root;

  const castShadow = opts.castShadow != null ? opts.castShadow : true;
  const receiveShadow = opts.receiveShadow != null ? opts.receiveShadow : true;
  const doomed = root.children.slice();
  for (const child of doomed) root.remove(child);
  for (const part of merged.parts) {
    if (!part.geometry.boundingSphere) part.geometry.computeBoundingSphere();
    const mesh = new THREE.Mesh(part.geometry, part.material);
    mesh.castShadow = castShadow;
    mesh.receiveShadow = receiveShadow;
    mesh.frustumCulled = true;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    root.add(mesh);
  }
  return root;
}

export function restoreStaticBatch(root) {
  if (!root || !root.userData || !root.userData[RECORD_KEY]) return false;
  const rec = root.userData[RECORD_KEY];
  for (const mesh of rec.batches) {
    if (mesh.parent) mesh.parent.remove(mesh);
    if (mesh.geometry) mesh.geometry.dispose();
  }
  for (const src of rec.sources) {
    if (src && src.mesh) src.mesh.visible = src.visible;
  }
  delete root.userData[RECORD_KEY];
  return true;
}
