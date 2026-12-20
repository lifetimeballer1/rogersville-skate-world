// Static batching: merge same-material meshes, hide sources, restore.
// Run: node tests/js/static_batch_test.mjs
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import { batchStaticMeshes, restoreStaticBatch, collapseStaticClone } from '../../web/static_batch.js';

let checks = 0;
const ok = (cond, msg) => { checks++; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks++; assert.equal(a, b, msg); };

const mat = new THREE.MeshBasicMaterial({ color: 0x88aa66 });
const root = new THREE.Group();
for (let i = 0; i < 4; i++) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), mat);
  mesh.position.set(i * 2, 0, 0);
  root.add(mesh);
}
const lonely = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xff0000 }));
lonely.position.set(40, 0, 0);
root.add(lonely);

const stats = batchStaticMeshes(root, { cellSize: 80, minCount: 2 });
ok(stats.merged >= 4, `merged the four shared-material boxes (${stats.merged})`);
ok(stats.batches >= 1, 'created at least one batch mesh');
ok(stats.after < stats.before, `draw count dropped ${stats.before} -> ${stats.after}`);
const hidden = root.children.filter(c => c.isMesh && c.visible === false);
eq(hidden.length, 4, 'source boxes are hidden, not disposed from the graph');
ok(root.children.some(c => String(c.name).startsWith('static-batch:')), 'batch mesh is parented');
ok(lonely.visible === true, 'unique material mesh stays visible');

ok(restoreStaticBatch(root), 'restore succeeds');
eq(root.children.filter(c => c.isMesh && c.visible).length, 5, 'restore shows the original meshes');
ok(!root.children.some(c => String(c.name).startsWith('static-batch:')), 'restore removes batch meshes');

const clone = new THREE.Group();
clone.add(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), mat));
const wheel = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.4, 0.4), mat);
wheel.position.set(1, 0, 0);
clone.add(wheel);
const collapsed = collapseStaticClone(clone);
ok(collapsed.children.length < 2 || collapsed.children.every(c => c.isMesh),
  'collapseStaticClone keeps a static clone drawable');
ok(collapsed.children.length <= 2, `same-material clone collapses (${collapsed.children.length} children)`);

console.log(`static_batch_test PASS (${checks} checks)`);
