// web/skater_three.js: the code-built skater. The group builds in Node (no DOM),
// named parts exist, the triangle count stays under budget, and the poses move
// the group while keeping the feet planted.
// Run: node tests/js/skater_three_test.mjs
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  createSkater, setSkaterPose, getSkaterPose, getSkaterStats,
  SKATER_TRI_BUDGET, SKATER_PART_NAMES, SKATER_POSE_NAMES,
} from '../../web/skater_three.js';

let checks = 0;
const ok = (cond, msg) => { checks++; assert.ok(cond, msg); };
const eq = (a, b, msg) => { checks++; assert.deepStrictEqual(a, b, msg); };

// ---- build --------------------------------------------------------------
const skater = createSkater();
ok(skater && skater.isGroup, 'createSkater returns a THREE.Group');
eq(skater.name, 'skater', 'group is named skater');
eq(getSkaterPose(skater), 'stand', 'default pose is stand');
ok(skater.parent === null, 'group starts unparented');

// ---- named parts --------------------------------------------------------
for (const name of SKATER_PART_NAMES) {
  const node = skater.getObjectByName(name);
  ok(node && node.isGroup, `part node "${name}" exists`);
  ok(node.userData.skaterPart === true, `"${name}" is flagged as a skater part`);
  const mesh = node.children.find((c) => c.isMesh && c.name === `${name}_mesh`);
  ok(mesh && mesh.isMesh, `"${name}" has an opaque mesh`);
  ok(mesh.geometry.attributes.position.count > 0, `"${name}" geometry has vertices`);
  ok(!!mesh.geometry.attributes.uv && !!mesh.geometry.attributes.color, `"${name}" has uv + vertex colours`);
  const ink = node.children.find((c) => c.name === `${name}_ink`);
  ok(ink && ink.isMesh, `"${name}" has an ink outline hull`);
  eq(ink.material.side, THREE.BackSide, `"${name}" outline is a BackSide hull`);
}
eq(SKATER_POSE_NAMES.join(','), 'stand,skate,push', 'three poses exported');

// hierarchy: limbs are chained so rotation propagates
for (const tag of ['L', 'R']) {
  ok(skater.getObjectByName(`lower_arm_${tag}`).parent.name === `upper_arm_${tag}`, `lower arm ${tag} hangs off upper arm`);
  ok(skater.getObjectByName(`hand_${tag}`).parent.name === `lower_arm_${tag}`, `hand ${tag} hangs off lower arm`);
  ok(skater.getObjectByName(`lower_leg_${tag}`).parent.name === `upper_leg_${tag}`, `lower leg ${tag} hangs off upper leg`);
  ok(skater.getObjectByName(`foot_${tag}`).parent.name === `lower_leg_${tag}`, `foot ${tag} hangs off lower leg`);
}
ok(skater.getObjectByName('bedroll').parent.name === 'backpack', 'bedroll rides on the backpack');
ok(skater.getObjectByName('canteen').parent.name === 'backpack', 'canteen rides on the backpack');
ok(skater.getObjectByName('backpack').parent.name === 'torso', 'backpack rides on the torso');
ok(skater.getObjectByName('head').parent.name === 'torso', 'head rides on the torso');

// ---- triangle budget + draw calls --------------------------------------
const stats = getSkaterStats(skater);
ok(stats.triangles > 4000, `skater has real detail (${stats.triangles} tris)`);
ok(stats.triangles < SKATER_TRI_BUDGET, `triangles ${stats.triangles} < budget ${SKATER_TRI_BUDGET}`);
eq(stats.parts, SKATER_PART_NAMES.length, `all ${SKATER_PART_NAMES.length} parts counted`);
eq(stats.drawCalls, SKATER_PART_NAMES.length * 2, `one draw call per mesh + hull (${stats.drawCalls})`);
ok(stats.outlineTriangles > 0 && stats.meshTriangles > 0, 'both body and ink hull triangles counted');

// ---- material look: toon, 3 band ramp, non-black ink, no gloss ----------
const bodyMat = skater.getObjectByName('torso_mesh').material;
yes: {
  ok(bodyMat.isMeshToonMaterial, 'body uses MeshToonMaterial (banded, matte)');
  ok(!!bodyMat.map && bodyMat.map.isDataTexture, 'body samples the generated DataTexture atlas');
  eq(bodyMat.map.image.width, 256, 'atlas width 256');
  eq(bodyMat.map.image.height, 256, 'atlas height 256');
  ok(!!bodyMat.gradientMap && bodyMat.gradientMap.image.width === 3, '3-texel gradient map (3 value bands)');
  eq(bodyMat.vertexColors, true, 'vertex colours are on');
  const inkMat = skater.getObjectByName('torso_ink').material;
  ok(inkMat.isMeshBasicMaterial, 'ink hull is unlit');
  const inkHex = inkMat.color.getHexString();
  ok(inkHex !== '000000', `ink is not pure black (#${inkHex})`);
}
const atlas = bodyMat.map.image.data;
let pureBlack = 0, pureWhite = 0, maxCh = 0;
for (let i = 0; i < atlas.length; i += 4) {
  const r = atlas[i], g = atlas[i + 1], b = atlas[i + 2];
  if (r === 0 && g === 0 && b === 0) pureBlack++;
  if (r === 255 && g === 255 && b === 255) pureWhite++;
  maxCh = Math.max(maxCh, r, g, b);
}
eq(pureBlack, 0, 'atlas has no pure-black pixel');
eq(pureWhite, 0, 'atlas has no pure-white pixel');
ok(maxCh <= 250, `atlas peak channel ${maxCh} stays below white`);

// ---- bounds in the rest (stand) pose -----------------------------------
skater.updateMatrixWorld(true);
const box = new THREE.Box3().setFromObject(skater);
ok(box.min.y > -0.06 && box.min.y < 0.06, `soles sit on the ground (min y ${box.min.y.toFixed(3)})`);
ok(box.max.y > 1.70 && box.max.y < 2.00, `height reads human (max y ${box.max.y.toFixed(3)})`);
ok(box.max.z > 0.15 && box.min.z < -0.40, `backpack and boots give depth (z ${box.min.z.toFixed(2)}..${box.max.z.toFixed(2)})`);

// ---- poses change the group, feet stay planted --------------------------
const snap = () => {
  skater.updateMatrixWorld(true);
  const world = (name) => skater.getObjectByName(name).getWorldPosition(new THREE.Vector3());
  return {
    rootY: skater.position.y,
    torsoQ: skater.getObjectByName('torso').quaternion.clone(),
    headQ: skater.getObjectByName('head').quaternion.clone(),
    elbowQ: skater.getObjectByName('lower_arm_L').quaternion.clone(),
    thighQ: skater.getObjectByName('upper_leg_L').quaternion.clone(),
    kneeQ: skater.getObjectByName('lower_leg_R').quaternion.clone(),
    footL: world('foot_L'),
    footR: world('foot_R'),
    handL: world('hand_L'),
  };
};
const differs = (a, b) => (
  Math.abs(a.rootY - b.rootY) > 0.02 || a.torsoQ.angleTo(b.torsoQ) > 0.1 ||
  a.headQ.angleTo(b.headQ) > 0.1 || a.elbowQ.angleTo(b.elbowQ) > 0.1 ||
  a.thighQ.angleTo(b.thighQ) > 0.1 || a.kneeQ.angleTo(b.kneeQ) > 0.1 ||
  a.footL.distanceTo(b.footL) > 0.02 || a.handL.distanceTo(b.handL) > 0.02
);

const stand = snap();
ok(setSkaterPose(skater, 'skate') === true, 'setSkaterPose accepts skate');
eq(getSkaterPose(skater), 'skate', 'pose reads skate');
const skate = snap();
ok(differs(stand, skate), 'skate pose differs from stand');
ok(skate.rootY < stand.rootY - 0.05, `skate crouches (root y ${skate.rootY.toFixed(3)})`);
ok(Math.abs(skate.footL.y - 0.12) < 0.03 && Math.abs(skate.footR.y - 0.12) < 0.03,
  `skate feet stay at ankle height (${skate.footL.y.toFixed(3)}, ${skate.footR.y.toFixed(3)})`);
ok(skate.footL.z > 0.12 && skate.footR.z < -0.08, 'skate stance is staggered front/back along the board line');
ok(skate.footL.distanceTo(skate.footR) > 0.28, 'skate feet are spread apart');
const boxSkate = new THREE.Box3().setFromObject(skater);
ok(boxSkate.min.y > -0.06 && boxSkate.min.y < 0.06, `skate soles still touch the ground (min y ${boxSkate.min.y.toFixed(3)})`);

ok(setSkaterPose(skater, 'push') === true, 'setSkaterPose accepts push');
eq(getSkaterPose(skater), 'push', 'pose reads push');
const push = snap();
ok(differs(skate, push), 'push pose differs from skate');
ok(push.footR.z < skate.footR.z - 0.05, 'push foot reaches back along the ground');
ok(Math.abs(push.footL.y - 0.12) < 0.03 && Math.abs(push.footR.y - 0.12) < 0.03, 'push feet stay planted');

ok(setSkaterPose(skater, 'stand') === true, 'setSkaterPose returns to stand');
const stand2 = snap();
ok(!differs(stand, stand2), 'stand pose restores the original transforms');
eq(getSkaterPose(skater), 'stand', 'pose reads stand again');

// invalid input is ignored, not thrown
eq(setSkaterPose(skater, 'moonwalk'), false, 'unknown pose is rejected');
eq(getSkaterPose(skater), 'stand', 'rejected pose leaves the current pose');
eq(setSkaterPose(null, 'skate'), false, 'null group is rejected');

// ---- option: outline off, pose on creation ------------------------------
const plain = createSkater({ outline: false, pose: 'skate' });
const plainStats = getSkaterStats(plain);
eq(plainStats.drawCalls, SKATER_PART_NAMES.length, 'outline:false drops the hull draw calls');
eq(plainStats.outlineTriangles, 0, 'outline:false drops hull triangles');
ok(plainStats.triangles < stats.triangles, 'outline:false lowers the triangle count');
eq(getSkaterPose(plain), 'skate', 'pose option is applied at creation');

console.log(`skater_three_test PASS (${checks} checks)`);
console.log(`  triangles ${stats.triangles} (body ${stats.meshTriangles} + ink ${stats.outlineTriangles}), budget ${SKATER_TRI_BUDGET}`);
console.log(`  draw calls ${stats.drawCalls} (${stats.parts} parts x body + hull), vertices ${stats.vertices}`);
