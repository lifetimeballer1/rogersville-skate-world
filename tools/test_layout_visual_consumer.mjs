// Headless tests for web/layout_visual_consumer.js against the real
// data/game/layout_corridor.json with synthetic templates standing in for
// the new GLBs. Run: node tools/test_layout_visual_consumer.mjs
import { readFileSync } from 'node:fs';
import * as THREE from '../web/three.module.js';
import {
  createLayoutVisualConsumer, mergeTemplateMeshes,
} from '../web/layout_visual_consumer.js';
import { createGroundAuthority } from '../web/ground_authority.js';

let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const near = (a, b, eps = 1e-6) => Math.abs(a - b) <= eps;

// Template like the shipped buildings: many small meshes, two materials,
// ground-centre pivot NOT at origin (edited-model drift the consumer must
// absorb). Nominal footprint 10 x 8, base at y=0.25, centre offset (1, -2).
function makeTemplate(meshCount = 40) {
  const root = new THREE.Group();
  const paint = new THREE.MeshStandardMaterial({ color: 0xcccccc });
  paint.name = 'mat_synthetic';
  const ink = new THREE.MeshStandardMaterial({ color: 0x111111 });
  ink.name = 'ink'; // shipped paint+ink GLBs name the outline material this
  for (let i = 0; i < meshCount; i++) {
    const geo = new THREE.BoxGeometry(10 / meshCount, 3, 8);
    const mesh = new THREE.Mesh(geo, i % 5 === 4 ? ink : paint);
    mesh.position.set(1 - 5 + (i + 0.5) * (10 / meshCount), 0.25 + 1.5, -2);
    root.add(mesh);
  }
  return root;
}

const merged = mergeTemplateMeshes(makeTemplate(151));
ok(merged && merged.meshCount === 151 && merged.parts.length === 2,
  `151-mesh template merges to 2 material parts (got ${merged && merged.parts.length})`);
ok(near(merged.nominal[0], 10, 1e-4) && near(merged.nominal[1], 8, 1e-4),
  `nominal footprint measured from bbox ${merged.nominal}`);
ok(near(merged.pivot[0], 1, 1e-4) && near(merged.pivot[1], 0.25, 1e-4) && near(merged.pivot[2], -2, 1e-4),
  `pivot is bbox ground-centre ${merged.pivot}`);
// Ranch/orchard-style template: many flat-colour materials + ink merge
// to one vertex-coloured part plus the droppable ink part, colours exact.
{
  const root = new THREE.Group();
  const cols = [0xff0000, 0x00ff00, 0x0000ff, 0xffff00];
  cols.forEach((c, i) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshStandardMaterial({ color: c }));
    m.material.name = 'flat-' + i;
    m.position.set(i, 0.5, 0);
    root.add(m);
  });
  const inkMesh = new THREE.Mesh(new THREE.BoxGeometry(4, 1, 1),
    new THREE.MeshStandardMaterial({ color: 0x111111 }));
  inkMesh.material.name = 'ink';
  inkMesh.position.set(1.5, 0.5, 0);
  root.add(inkMesh);
  const flat = mergeTemplateMeshes(root);
  const vc = flat.parts.find(part => part.material.vertexColors);
  ok(flat.parts.length === 2 && vc && flat.parts.some(part => part.isInk),
    `flat-colour materials merge to 1 vertex-colour part + ink (got ${flat.parts.length})`);
  const colAttr = vc.geometry.getAttribute('color');
  const seen = new Set();
  for (let i = 0; i < colAttr.count; i++) {
    seen.add([colAttr.getX(i), colAttr.getY(i), colAttr.getZ(i)]
      .map(v => Math.round(v * 255)).join(','));
  }
  ok(seen.size === cols.length, `vertex colours preserve every flat material (${[...seen].join(' ')})`);
}
ok(mergeTemplateMeshes(new THREE.Group()) === null, 'empty template rejected, no throw');
ok(mergeTemplateMeshes(null) === null, 'null template rejected, no throw');

const doc = JSON.parse(readFileSync(new URL('../data/game/layout_corridor.json', import.meta.url), 'utf8'));
const modelIds = [...new Set(doc.placements.map(p => p.modelId))];
const templates = Object.fromEntries(modelIds.map(id => [id, makeTemplate()]));
const groundAuthority = createGroundAuthority();
groundAuthority.setDem(() => 5);
const scene = new THREE.Scene();
const consumer = createLayoutVisualConsumer({ scene, groundAuthority, data: doc, templates });
const d = consumer.debug();
ok(d.active === doc.placements.length && d.rejected === 0 && d.skipped === 0,
  `all ${doc.placements.length} real placements active (active=${d.active} rejected=${d.rejected} skipped=${d.skipped})`);
ok(d.landmarksSkipped === doc.landmarks.length,
  `landmarks not duplicated here (${d.landmarksSkipped} skipped)`);
ok(Object.keys(d.byZone).length === 5, `five zones spawn ${JSON.stringify(d.byZone)}`);
ok(d.cells > modelIds.length && d.instancedMeshes === d.cells * 2,
  `cell-instanced: ${d.instancedMeshes} meshes in ${d.cells} cells for ${d.active} buildings (${modelIds.length} models)`);
ok(consumer.group.children.every(m => m.frustumCulled && m.castShadow
    && m.boundingSphere && Number.isFinite(m.boundingSphere.radius)
    && m.boundingSphere.radius < d.cellSizeM),
  'every cell mesh frustum-culls on a cell-sized bounding sphere (main + shadow pass)');
ok(scene.children.includes(consumer.group), 'group added to scene');

// Instance transform: anchor on ground authority, scale clamped, pivot seated.
{
  const mesh = consumer.group.children[0];
  const m = new THREE.Matrix4();
  mesh.getMatrixAt(0, m);
  const pos = new THREE.Vector3().setFromMatrixPosition(m);
  ok(Number.isFinite(pos.x) && Number.isFinite(pos.z), `instance placed at ${pos.x.toFixed(1)},${pos.z.toFixed(1)}`);
  // Base of the scaled template sits on the ground height (5): pivot y
  // 0.25 * scale is subtracted, so transformed pivot point y == 5.
  const pivotWorld = new THREE.Vector3(1, 0.25, -2).applyMatrix4(m);
  ok(near(pivotWorld.y, 5, 1e-4), `ground-centre pivot seated on ground authority (y=${pivotWorld.y})`);
  const scale = new THREE.Vector3().setFromMatrixScale(m);
  ok(scale.x >= 0.7 - 1e-9 && scale.x <= 1.4 + 1e-9 && near(scale.x, scale.y) && near(scale.x, scale.z),
    `uniform editable-fit scale clamped [0.7,1.4] (${scale.x.toFixed(3)})`);
}

// Reseat on ground-authority upgrade.
groundAuthority.setGrid(() => 9);
{
  const mesh = consumer.group.children[0];
  const m = new THREE.Matrix4();
  mesh.getMatrixAt(0, m);
  const pivotWorld = new THREE.Vector3(1, 0.25, -2).applyMatrix4(m);
  ok(near(pivotWorld.y, 9, 1e-4), `reseat follows ground upgrade (y=${pivotWorld.y})`);
}

// Downtown culling: distance set, ink LOD and real frustum intersection
// bound submitted triangles far below the whole-town set.
{
  const downtown = consumer.update(2305, -2658); // strip-downtown centroid
  const dd = consumer.debug();
  ok(downtown > 0 && downtown < d.active / 3,
    `downtown distance set ${downtown}/${d.active} buildings in ${dd.visibleCells}/${dd.cells} cells`);
  ok(dd.inkHiddenCells > 0 && dd.distanceVisibleTriangles < dd.instanceTriangles / 4,
    `ink LOD past ${dd.inkRadiusM}m: ${(dd.distanceVisibleTriangles / 1e6).toFixed(2)}M distance-visible tris of ${(dd.instanceTriangles / 1e6).toFixed(2)}M total (synthetic templates)`);
  const flagged = consumer.group.children.filter(m => m.visible);
  ok(flagged.some(m => !m.name.endsWith('-1')) && flagged.every(m => m.visible),
    'paint cells stay visible downtown while far ink cells hide');
  // A real camera frustum at downtown must intersect only part of the
  // distance-visible cells: behind-camera cells are culled, not drawn.
  const camera = new THREE.PerspectiveCamera(70, 0.5, 0.1, 950);
  camera.position.set(2305, 8, 2658);
  camera.lookAt(2305, 4, 2658 - 100); // looking north (-z is +y in town frame)
  camera.updateMatrixWorld(true);
  const frustum = new THREE.Frustum().setFromProjectionMatrix(
    new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  const inFrustum = flagged.filter(m => frustum.intersectsObject(m));
  ok(inFrustum.length > 0 && inFrustum.length < flagged.length,
    `frustum culls downtown cells: ${inFrustum.length}/${flagged.length} distance-visible meshes intersect the camera`);
}

// Distance toggling bounds visible cells; small moves are a no-op.
const far = consumer.update(100000, 100000);
ok(far === 0, 'no instances submitted far from town');
const home = consumer.update(26, -630); // 1295 spawn
ok(home > 0 && home < d.active, `spawn view submits ${home}/${d.active} buildings`);
ok(consumer.update(30, -635) === home, 'small focus move does not retoggle');

// Old-building suppression: exact record id, nothing else.
const sample = doc.placements[0];
ok(consumer.blocksRecord(sample.id), 'active placement blocks its old town record');
ok(!consumer.blocksRecord('osm/way/does-not-exist') && !consumer.blocksRecord(null),
  'unknown records not blocked');
const boxes = consumer.clearBoxes();
ok(boxes.length === d.active + (doc.mapClearBoxes || []).length
  && boxes.every(b => b.halfW > 1 && b.halfD > 1)
  && boxes.some(b => b.clearOnly && b.id === 'umc-51-old-mass'),
  'clear box per active placement + clear-only old-mass boxes, clearance ring');

// Blender-map cut: building-layer triangle inside a clear box is removed,
// road-layer triangle at the same spot is protected.
{
  const map = new THREE.Group();
  const tri = () => {
    const geo = new THREE.BufferGeometry();
    const [x, y] = sample.anchor;
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
      x - 1, 0, -y - 1, x + 1, 0, -y - 1, x, 3, -y + 1,
    ]), 3));
    geo.setIndex([0, 1, 2]);
    return geo;
  };
  const building = new THREE.Mesh(tri(), new THREE.MeshBasicMaterial());
  building.name = 'Tier1_Rogersville_Buildings';
  const road = new THREE.Mesh(tri(), new THREE.MeshBasicMaterial());
  road.name = 'Roads_Tier1_Core';
  map.add(building, road);
  const stats = consumer.applyToMap(map);
  ok(stats.removedTriangles === 1 && building.geometry.index.count === 0 && !building.visible,
    `old building triangle cut (${JSON.stringify(stats)})`);
  ok(road.geometry.index.count === 3 && road.visible, 'actual road geometry never cut');
}

// Missing / ref-only models spawn nothing; old building stays unblocked.
{
  const partial = createLayoutVisualConsumer({
    data: {
      frame: 'town.json scene metres',
      zones: [{ id: 'homestead' }],
      landmarks: [],
      placements: [
        { id: 'a', zone: 'homestead', modelId: 'ranch-house', anchor: [0, 0], yaw: 0, footprint: [10, 8] },
        { id: 'b', zone: 'homestead', modelId: 'metal-barn', anchor: [50, 0], yaw: 90, footprint: [10, 8] },
        { id: 'c', zone: 'homestead', modelId: 'town-hall', anchor: [100, 0], yaw: 0, footprint: [10, 8] },
        { id: 'a', zone: 'homestead', modelId: 'ranch-house', anchor: [0, 0], yaw: 0, footprint: [10, 8] },
        { id: 'e', zone: 'homestead', modelId: 'ranch-house', anchor: [200, 0], footprint: [10, 8] },
      ],
    },
    templates: { 'ranch-house': makeTemplate(4) },
    groundHeight: () => 0,
  });
  const pd = partial.debug();
  ok(pd.active === 1 && partial.blocksRecord('a') && !partial.blocksRecord('b') && !partial.blocksRecord('c'),
    `only loaded new model spawns (active=${pd.active} skipped=${pd.skipped} rejected=${pd.rejected})`);
  partial.dispose();
}

consumer.setVisible(false);
ok(!consumer.group.visible && !consumer.visible, 'setVisible hides layer');
consumer.dispose();
ok(!scene.children.includes(consumer.group), 'dispose removes group');

console.log(fails ? `layout_visual_consumer FAIL (${fails})` : 'layout_visual_consumer PASS');
process.exit(fails ? 1 : 0);
