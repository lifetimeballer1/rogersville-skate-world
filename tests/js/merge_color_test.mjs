// Regression: mergeTemplateMeshes must denormalize GLB COLOR_0 (Uint16 normalized)
// when it merges same-material parts into one Float32 colour buffer. Without this
// a pickup/sedan body (paint + 4 wheels share one material) turns pure white.
// Run: node tests/js/merge_color_test.mjs
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import { mergeTemplateMeshes } from '../../web/layout_visual_consumer.js';

const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true });
const mk = (offset) => {
  const g = new THREE.BoxGeometry(1, 1, 1);
  const n = g.getAttribute('position').count;
  const c = new Uint16Array(n * 4);
  for (let i = 0; i < n; i++) {
    c[i * 4] = 65535; c[i * 4 + 1] = 32768; c[i * 4 + 2] = 0; c[i * 4 + 3] = 65535;
  }
  g.setAttribute('color', new THREE.Uint16BufferAttribute(c, 4, true));
  const m = new THREE.Mesh(g, mat);
  m.position.x = offset;
  return m;
};
const root = new THREE.Group();
root.add(mk(0), mk(2));
const tpl = mergeTemplateMeshes(root);
assert.ok(tpl && tpl.parts.length === 1, 'same-material parts merge into one');
const col = tpl.parts[0].geometry.getAttribute('color');
assert.equal(col.itemSize, 4);
for (let i = 0; i < col.count; i++) {
  assert.ok(Math.abs(col.getX(i) - 1) < 1e-6, 'red is 1.0, not 65535');
  assert.ok(Math.abs(col.getY(i) - 32768 / 65535) < 1e-4, 'green is denormalized');
  assert.ok(Math.abs(col.getZ(i)) < 1e-6, 'blue is 0');
}
console.log('merge_color_test PASS (denormalized COLOR_0 merge)');
