// Lazy v2 Ink-and-Watercolor nature GLB extractor for InstancedMesh swapping.
// Separates a loaded GLB scene into { body, ink } geometry+material pairs so
// world_dressing.js, visual_dressing.js, and overgrowth.js can swap procedural
// meshes to baked watercolor GLBs with #14110F inverted-hull outlines while
// keeping draw calls minimal on iPhone 14+.

import * as THREE from './three.module.js';

export const NATURE_MODEL_IDS = Object.freeze({
  oak: 'nature-oak-tree',
  gnarlOak: 'nature-gnarl-oak',
  pine: 'nature-pine-tree',
  clusterPine: 'nature-cluster-pine',
  bush: 'nature-bush-cluster',
  rock: 'nature-rock-boulder',
  stumpLog: 'nature-stump-log',
});

function prepareMaterial(mat, isInk) {
  if (!mat) return null;
  const m = typeof mat.clone === 'function' ? mat.clone() : mat;
  m.fog = true;
  m.side = THREE.FrontSide;
  if (isInk) {
    m.roughness = 1.0;
    m.metalness = 0.0;
    if (m.color && typeof m.color.setHex === 'function') m.color.setHex(0x14110f);
  } else {
    if (typeof m.roughness === 'number') m.roughness = Math.max(0.88, m.roughness);
    if (typeof m.metalness === 'number') m.metalness = 0.0;
  }
  m.needsUpdate = true;
  return m;
}

function bakedGeometry(mesh, scale = 1) {
  const geo = mesh.geometry && typeof mesh.geometry.clone === 'function'
    ? mesh.geometry.clone()
    : mesh.geometry;
  if (!geo) return null;
  mesh.updateWorldMatrix(true, false);
  if (mesh.matrixWorld && typeof geo.applyMatrix4 === 'function') {
    geo.applyMatrix4(mesh.matrixWorld);
  }
  if (scale !== 1 && typeof geo.scale === 'function') {
    geo.scale(scale, scale, scale);
  }
  if (typeof geo.computeBoundingSphere === 'function') geo.computeBoundingSphere();
  return geo;
}

export function extractNatureParts(scene, { scale = 1 } = {}) {
  if (!scene || typeof scene.traverse !== 'function') return null;
  if (typeof scene.updateMatrixWorld === 'function') scene.updateMatrixWorld(true);
  let body = null;
  let ink = null;
  scene.traverse((obj) => {
    if (!obj || !obj.isMesh || !obj.geometry) return;
    const isInk = typeof obj.name === 'string' && obj.name.toLowerCase().includes('_ink');
    if (isInk && !ink) {
      const geo = bakedGeometry(obj, scale);
      const mat = prepareMaterial(obj.material, true);
      if (geo && mat) ink = { geometry: geo, material: mat };
    } else if (!isInk && !body) {
      const geo = bakedGeometry(obj, scale);
      const mat = prepareMaterial(obj.material, false);
      if (geo && mat) body = { geometry: geo, material: mat };
    }
  });
  return body ? { body, ink } : null;
}

export function triCountOfGeometry(geo) {
  if (!geo) return 0;
  if (geo.index) return Math.floor(geo.index.count / 3);
  const p = geo.getAttribute && geo.getAttribute('position');
  return p ? Math.floor(p.count / 3) : 0;
}
