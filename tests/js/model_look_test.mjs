// Generic new-model look upgrade: emissive lift + rim on any new GLB clone
// (rider, prop, building) with no extra lights or draw calls. Run directly:
//   node tests/js/model_look_test.mjs
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  enhanceModelLook, setModelLookNight, disposeRiderLook, setRiderRim,
} from '../../web/player_look.js';

function makeScene() {
  const root = new THREE.Group();
  root.name = 'PropTest_Root';
  const tex = new THREE.Texture();
  tex.name = 'test_atlas';
  const paint = new THREE.MeshPhysicalMaterial({ map: tex, color: 0xffffff });
  paint.name = 'mat_prop';
  const ink = new THREE.MeshStandardMaterial({ color: 0x2a1c14 });
  ink.name = 'ink';
  const glass = new THREE.MeshStandardMaterial({ color: 0x223344, transparent: true, opacity: 0.4 });
  glass.name = 'glass';
  const basic = new THREE.MeshBasicMaterial({ color: 0x00ff00 });
  const paintMesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), paint);
  paintMesh.name = 'PropTest_Paint';
  const inkMesh = new THREE.Mesh(new THREE.BoxGeometry(1.02, 1.02, 1.02), ink);
  inkMesh.name = 'PropTest_ink';
  const glassMesh = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 0.2), glass);
  glassMesh.name = 'PropTest_Glass';
  const basicMesh = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 0.2), basic);
  basicMesh.name = 'PropTest_Card';
  root.add(paintMesh, inkMesh, glassMesh, basicMesh);
  return { root, tex, paint, ink, glass, basic, paintMesh, inkMesh, glassMesh, basicMesh };
}

// 1. Generic non-skinned model: lift + rim, templates untouched.
const s = makeScene();
enhanceModelLook(s.root, { lift: 0.25, inkLift: 1.0 });

assert.notEqual(s.paintMesh.material, s.paint, 'paint material cloned per clone');
assert.notEqual(s.inkMesh.material, s.ink, 'ink material cloned per clone');
assert.equal(s.paint.emissiveMap, null, 'template paint material untouched');
assert.equal(s.paint.emissive.getHex(), 0, 'template paint emissive untouched');
assert.equal(s.ink.emissive.getHex(), 0, 'template ink emissive untouched');

const pm = s.paintMesh.material;
assert.equal(pm.isMeshStandardMaterial, true, 'physical specular paint converts to MeshStandardMaterial');
assert.equal(!!pm.isMeshPhysicalMaterial, false, 'converted paint is no longer physical');
assert.equal(s.paint.isMeshPhysicalMaterial, true, 'template paint stays physical');
assert.equal(pm.emissiveMap, s.tex, 'textured paint uses its own atlas as emissiveMap');
assert.equal(pm.emissive.getHex(), 0xffffff, 'textured paint emissive is white');
assert.ok(Math.abs(pm.emissiveIntensity - 0.25) < 1e-6, 'day paint lift applied as emissiveIntensity');
assert.equal(pm.metalness, 0, 'watercolor paint metalness locked to 0');
assert.ok(pm.roughness >= 0.90, 'watercolor paint roughness is matte');
assert.ok(pm.envMapIntensity <= 0.18, 'watercolor paint env intensity stays low');
assert.equal(pm.map, s.tex, 'shared paint atlas kept (no texture copy)');

const im = s.inkMesh.material;
assert.equal(im.isMeshStandardMaterial, true, 'physical ink converts to MeshStandardMaterial');
assert.equal(im.roughness, 1, 'ink hull stays fully rough');
assert.equal(im.envMapIntensity, 0, 'ink hull takes no environment specular');
assert.equal(im.emissiveMap, null, 'untextured ink has no emissiveMap');
assert.ok(im.emissive.r > 0 && im.emissive.g > 0 && im.emissive.b > 0, 'ink gets own-colour lift');
assert.ok(im.emissive.r < 0.05, 'ink lift stays dark (own colour, not white)');
assert.ok(Math.abs(im.emissiveIntensity - 1.0) < 1e-6, 'day ink lift applied as emissiveIntensity');
assert.equal(im.userData.__rswRimUniforms, undefined,
  'ink hull gets no rim (Fresnel would light the whole hull)');
assert.equal(s.ink.onBeforeCompile, THREE.Material.prototype.onBeforeCompile,
  'template ink material untouched');

// 1b. Night amount scales the lift without touching templates or lights.
assert.equal(setModelLookNight(1), 1, 'setModelLookNight returns clamped night');
assert.ok(Math.abs(pm.emissiveIntensity - 0.50) < 1e-6, 'night paint lift raised');
assert.ok(Math.abs(im.emissiveIntensity - 3.6) < 1e-6, 'night ink lift raised');
assert.equal(s.paint.emissiveIntensity, 1, 'template paint emissiveIntensity untouched by night');
assert.equal(s.ink.emissiveIntensity, 1, 'template ink emissiveIntensity untouched by night');
setModelLookNight(0);
assert.ok(Math.abs(pm.emissiveIntensity - 0.25) < 1e-6, 'day paint lift restored');
assert.ok(Math.abs(im.emissiveIntensity - 1.0) < 1e-6, 'day ink lift restored');

assert.equal(s.glassMesh.material, s.glass, 'transparent glass is left as authored');
assert.equal(s.basicMesh.material, s.basic, 'mesh-basic material is left as authored');
assert.equal(s.paintMesh.castShadow, true, 'paint casts shadow');
assert.equal(s.paintMesh.receiveShadow, true, 'paint receives shadow');

// 2. Rim is a Fresnel term in the existing shader (no extra draw call).
const shader = { uniforms: {}, fragmentShader: '#include <common>\n#include <opaque_fragment>' };
pm.onBeforeCompile(shader, {});
assert.ok(shader.uniforms.uRswRimStrength, 'rim strength uniform injected');
assert.ok(shader.uniforms.uRswRimColor, 'rim colour uniform injected');
assert.ok(shader.fragmentShader.includes('uRswRimStrength'), 'rim term added to fragment shader');
assert.ok(shader.fragmentShader.includes('NUM_DIR_LIGHTS'), 'rim uses the existing key light');
assert.ok(shader.fragmentShader.includes('rswCel'), 'subtle cel contrast is in the rim block');
assert.match(pm.customProgramCacheKey(), /^rsw-rim-v2\|/, 'rim program cache key set');

// 3. Idempotent: a second call keeps the same material clones and count.
const ownedBefore = s.root.userData.__rswLookMats.length;
enhanceModelLook(s.root);
assert.equal(s.paintMesh.material, pm, 'second call keeps material clone');
assert.equal(s.root.userData.__rswLookMats.length, ownedBefore, 'second call adds no materials');

// 4. setRiderRim reaches new-model materials (same uniform path as old rider).
assert.equal(setRiderRim(s.root, { strength: 0.3 }), true, 'rim update hits owned materials');
assert.ok(Math.abs(shader.uniforms.uRswRimStrength.value - 0.3) < 1e-6,
  'rim uniform value updated');

// 5. Pedestrian options: no shadow casting, lower lift, same generic path.
const ped = makeScene();
enhanceModelLook(ped.root, { pedestrian: true });
assert.equal(ped.paintMesh.castShadow, false, 'pedestrian does not cast shadow');
assert.ok(ped.paintMesh.material.emissiveIntensity < pm.emissiveIntensity,
  'pedestrian lift is lower than player lift');
// A clone created while night is active starts at the night lift.
setModelLookNight(1);
const late = makeScene();
enhanceModelLook(late.root, { night: 1 });
assert.ok(Math.abs(late.paintMesh.material.emissiveIntensity - 0.50) < 1e-6,
  'clone created at night starts lifted');
setModelLookNight(0);

// 6. Dispose restores template materials and drops owned clones.
let disposed = 0;
const origDispose = pm.dispose.bind(pm);
pm.dispose = () => { disposed += 1; origDispose(); };
disposeRiderLook(s.root);
assert.equal(s.paintMesh.material, s.paint, 'dispose restores template paint material');
assert.equal(s.inkMesh.material, s.ink, 'dispose restores template ink material');
assert.ok(disposed >= 1, 'dispose disposes owned material clones');
assert.equal(s.root.userData.__rswModelLookEnhanced, false, 'dispose clears the enhanced flag');
enhanceModelLook(s.root, { lift: 0.1 });
assert.notEqual(s.paintMesh.material, s.paint, 'clone can be enhanced again after dispose');

// 7. Authored emissive is kept (e.g. a lamp or taillight model).
const lamp = makeScene();
lamp.paint.emissive.setHex(0xff8800);
enhanceModelLook(lamp.root);
assert.equal(lamp.paintMesh.material.emissive.getHex(), 0xff8800, 'authored emissive kept');

// 8. Missing/broken input never throws.
assert.doesNotThrow(() => enhanceModelLook(null));
assert.doesNotThrow(() => enhanceModelLook({}));

console.log('PASS enhanceModelLook: generic lift + rim, templates untouched, idempotent, dispose restores');
