// three r169 SkinnedMesh.copy shares the skeleton, so a plain clone(true)
// would skin against the template's (never animated) bones. SkeletonUtils is
// not vendored in web/examples, so do its one job inline: clone, then point
// each skinned mesh at the clone's same-named bones.
import * as THREE from './three.module.js';

export function cloneSkinnedScene(src) {
  const clone = src.clone(true);
  const bonesByName = new Map();
  clone.traverse(o => { if (o.isBone) bonesByName.set(o.name, o); });
  // Remember this character's standing hip height before any clip moves it
  // (bindAnimPack fits the shared pack to it).
  const hips = bonesByName.get('hips');
  if (hips && hips.userData.restY === undefined) hips.userData.restY = hips.position.y;
  clone.traverse(o => {
    if (!o.isSkinnedMesh || !o.skeleton) return;
    const bones = o.skeleton.bones.map(b => bonesByName.get(b.name) || b);
    o.skeleton = new THREE.Skeleton(bones,
      o.skeleton.boneInverses.map(m => m.clone()));
  });
  return clone;
}
