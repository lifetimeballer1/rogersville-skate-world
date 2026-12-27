import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import { register } from 'node:module';
const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
register('data:text/javascript,' + encodeURIComponent(
  `export async function resolve(spec, ctx, next) {
     if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
     return next(spec, ctx);
   }`));
const { beaconStrength } = await import('../../web/guided_start.js');
const { createOvergrowth } = await import('../../web/overgrowth.js');
const { createRoadShade, canopyMaterial } = await import('../../web/painted_canopy.js');

assert.equal(beaconStrength(3), 0);
assert.equal(beaconStrength(7), 0);
assert.equal(beaconStrength(18.5), 0.5);
assert.equal(beaconStrength(100), 1);
assert.equal(canopyMaterial(), null);
assert.equal(createRoadShade(), null);

// Exercise the actual browser geometry path with a recording 2D context.
let stamps = 0;
const ctx = {
  save() {}, restore() {}, translate() {}, rotate() {}, fillRect() {}, clearRect() {},
  beginPath() {}, moveTo() {}, lineTo() {}, stroke() {}, ellipse() {},
  fill() { assert.match(this.fillStyle, /^#[a-f0-9]{6}$/i); },
  drawImage(atlas) { assert.equal(atlas.width, 512); stamps++; },
};
globalThis.document = { createElement: () => ({ getContext: () => ctx }) };
const roadShade = createRoadShade();
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xffeebb, 15, 250);
const town = {
  spawn: { x: 26, y: -630 },
  roads: [{ highway: 'residential', pts: [[26, -900], [60, -650], [154, -683]] }],
  buildings: [], water: [],
};
const grove = createOvergrowth({ scene, town, quality: 0, roadShade, groundHeight: () => 0 });
const foliage = scene.getObjectByName('Overgrowth_matureA').material;
assert.ok(foliage.alphaTest > 0 && !foliage.transparent && foliage.map);
for (const kind of ['matureA', 'matureB', 'brush', 'sapling']) {
  const mesh = scene.getObjectByName('Overgrowth_' + kind);
  assert.equal(mesh.material, foliage);
  const { position, uv } = mesh.geometry.attributes;
  assert.equal(position.count, uv.count);
  assert.ok(position.array.every(Number.isFinite));
  assert.ok(uv.array.every(x => x >= 0 && x <= 1));
  if (kind.startsWith('mature')) assert.ok(position.count / 3 < 64);
}
const shader = { ...THREE.ShaderLib.standard, uniforms: {} };
roadShade.bind(shader);
const light = shader.uniforms.uCrownLight.value;
roadShade.setSun([80, 1, 60], 0, 0);
assert.ok(light.x > 0 && light.y < 0 && Math.hypot(light.x, light.y) <= 21.001);
assert.equal(light.z, 1);
roadShade.setSun([80, 1, 60], 0, 1);
assert.equal(light.z, 0);
roadShade.setSun([80, 1, 60], 1, 0);
assert.equal(light.z, 0);
const initial = stamps;
assert.ok(initial > 0);
grove.update(0.1, null, {x: 29, y: -630});
assert.equal(stamps, initial);
grove.update(0.1, null, {x: 74, y: -630});
assert.ok(stamps > initial);
let released = false;
foliage.map.addEventListener('dispose', () => { released = true; });
grove.dispose();
assert.ok(released);
delete globalThis.document;
console.log('Quiet approach passed');
