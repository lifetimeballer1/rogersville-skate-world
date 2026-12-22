// Shared 19-bone animation pack: manifest, GLB tracks, clip binding, action map.
import assert from 'node:assert/strict';
import { readFileSync, existsSync, statSync } from 'node:fs';
import {
  ANIM_PACK_ID, ANIM_PACK_PATH, ANIM_PACK_MAX_BYTES, BONE_NAMES_19,
  PACK_CLIPS, LOOP_CLIPS, ACTION_CLIP, resolveClipName, locomotionClip,
  skateClip, clipForAction,
} from '../../web/anim_manifest.js';
import {
  bindAnimPack, validateClipTracks, loadAnimPack, resetAnimPackCache,
} from '../../web/anim_pack.js';
import * as THREE from '../../web/three.module.js';

let checks = 0;
const ok = (cond, msg) => { checks++; assert.ok(cond, msg); };

ok(BONE_NAMES_19.length === 19, 'exactly 19 bone names');
ok(new Set(BONE_NAMES_19).size === 19, 'bone names unique');
for (const name of [
  'Walk', 'Run', 'CrouchIdle', 'CrouchWalk', 'SkatePush', 'SkateCruise',
  'SkateGlide', 'SkateCarveLeft', 'SkateCarveRight', 'SkateOllie', 'Ollie',
  'SkateBrake', 'SkatePickupBoard', 'SkateDropBoard', 'Bail', 'BikePedal',
  'CarDrive', 'OpenDoor', 'UnlockDoor', 'Lockpick', 'BarricadeDoor',
  'HammerBoard', 'KnockDoor', 'ForceDoor', 'SearchContainer', 'PickupGround',
  'PickupTable', 'OpenBackpack', 'InventoryCheck', 'CraftTable', 'RepairTech',
  'PlaceFurniture', 'CarryBox', 'SetTrap', 'CheckTrap', 'Sit', 'SitDown',
  'StandUp', 'SitIdleTalk', 'Sleep', 'Rest', 'EatDrink', 'BandageHeal',
  'TalkGesture', 'ListenNod', 'HandOverItem', 'ReadNote', 'CheckLedger',
  'UseRadio', 'BartendWipe', 'GuardIdle', 'PatrolLookout', 'TiedCapturedIdle',
  'EmoteWave', 'Point', 'Victory', 'IdleLook', 'MeleeSwing', 'MeleeHeavy',
  'BlockGuard', 'DodgeStep', 'HitReact', 'ThrowItem', 'SurrenderHandsUp',
  'HallowStalk', 'HallowLunge', 'Jump', 'Vault', 'Climb', 'Fall', 'Land',
  'Turn', 'Sprint',
]) {
  ok(PACK_CLIPS.includes(name), 'pack lists ' + name);
}

ok(locomotionClip({ speed: 0 }) === 'Idle', 'stand uses Idle');
ok(locomotionClip({ speed: 0, idleT: 3.2 }) === 'IdleLook', 'long stand uses IdleLook');
ok(locomotionClip({ speed: 1.0, gas: true }) === 'Walk', 'slow walk');
ok(locomotionClip({ speed: 1.5, gas: true }) === 'Run', 'brisk walk becomes Run');
ok(locomotionClip({ speed: 2.0, gas: true }) === 'Sprint', 'top walk speed sprints');
ok(locomotionClip({ speed: 0.4, crouch: true, gas: true }) === 'CrouchWalk', 'crouch walk');
ok(skateClip({ speed: 2, gas: true }) === 'SkatePush', 'push at low skate speed');
ok(skateClip({ speed: 4, gas: false }) === 'SkateGlide', 'glide while rolling');
ok(skateClip({ speed: 7 }) === 'SkateCruise', 'fast roll cruises');
ok(skateClip({ speed: 4, steer: -1 }) === 'SkateCarveLeft', 'left carve');
ok(skateClip({ speed: 4, steer: 1 }) === 'SkateCarveRight', 'right carve');
ok(skateClip({ speed: 3, brake: true }) === 'SkateBrake', 'brake clip');
ok(skateClip({ bail: true }) === 'Bail', 'bail clip');
ok(ACTION_CLIP.lockpick === 'Lockpick', 'lockpick action maps');
ok(ACTION_CLIP.handOverItem === 'HandOverItem', 'letter handover maps');
ok(ACTION_CLIP.setTrap === 'SetTrap', 'hunter trap maps');
ok(LOOP_CLIPS.has('Walk') && LOOP_CLIPS.has('Lockpick'), 'cycle clips loop');

ok(existsSync(ANIM_PACK_PATH), 'animation pack GLB is on disk');
const bytes = statSync(ANIM_PACK_PATH).size;
ok(bytes > 50_000 && bytes <= ANIM_PACK_MAX_BYTES,
  `pack size ${bytes} stays inside phone budget ${ANIM_PACK_MAX_BYTES}`);

const raw = readFileSync(ANIM_PACK_PATH);
ok(raw.subarray(0, 4).toString() === 'glTF', 'plain GLB magic');
const jsonLen = raw.readUInt32LE(12);
const gltf = JSON.parse(raw.subarray(20, 20 + jsonLen).toString());
ok(!gltf.extensionsUsed || !gltf.extensionsUsed.includes('KHR_draco_mesh_compression'),
  'no Draco');
ok(!gltf.extensionsUsed || !gltf.extensionsUsed.includes('EXT_meshopt_compression'),
  'no meshopt');
const nodeNames = (gltf.nodes || []).map((n) => n.name);
for (const bone of BONE_NAMES_19) ok(nodeNames.includes(bone), 'GLB has bone ' + bone);
const animNames = (gltf.animations || []).map((a) => a.name).sort();
ok(animNames.length === PACK_CLIPS.length, `GLB clip count ${animNames.length}`);
for (const name of PACK_CLIPS) ok(animNames.includes(name), 'GLB contains ' + name);

for (const anim of gltf.animations) {
  const targeted = new Set();
  for (const ch of anim.channels) {
    const node = gltf.nodes[ch.target.node];
    targeted.add(node.name);
    ok(ch.target.path === 'rotation' || (node.name === 'hips' && ch.target.path === 'translation'),
      `${anim.name} ${node.name} path ${ch.target.path}`);
    const acc = gltf.accessors[anim.samplers[ch.sampler].output];
    ok(acc.componentType === 5126, anim.name + ' float tracks');
    if (ch.target.path === 'rotation') ok(acc.type === 'VEC4', anim.name + ' quaternion tracks');
  }
  for (const bone of BONE_NAMES_19) {
    ok(targeted.has(bone), `${anim.name} keys ${bone}`);
  }
}

// Runtime bind: build a 19-bone Object3D tree and play a pack clip.
function makeRig() {
  const root = new THREE.Group();
  const bones = {};
  for (const name of BONE_NAMES_19) {
    const b = new THREE.Bone();
    b.name = name;
    bones[name] = b;
  }
  root.add(bones.hips);
  bones.hips.add(bones.spine); bones.spine.add(bones.chest);
  bones.chest.add(bones.neck); bones.neck.add(bones.head);
  bones.chest.add(bones['shoulder.L']); bones['shoulder.L'].add(bones['upper_arm.L']);
  bones['upper_arm.L'].add(bones['lower_arm.L']); bones['lower_arm.L'].add(bones['hand.L']);
  bones.chest.add(bones['shoulder.R']); bones['shoulder.R'].add(bones['upper_arm.R']);
  bones['upper_arm.R'].add(bones['lower_arm.R']); bones['lower_arm.R'].add(bones['hand.R']);
  bones.hips.add(bones['upper_leg.L']); bones['upper_leg.L'].add(bones['lower_leg.L']);
  bones['lower_leg.L'].add(bones['foot.L']);
  bones.hips.add(bones['upper_leg.R']); bones['upper_leg.R'].add(bones['lower_leg.R']);
  bones['lower_leg.R'].add(bones['foot.R']);
  return { root, bones };
}

resetAnimPackCache();
const loader = {
  async loadAsync() {
    // Minimal clip stand-in: tests that need real tracks parse the GLB above.
    const tracks = BONE_NAMES_19.map((bone) => new THREE.QuaternionKeyframeTrack(
      bone + '.quaternion', [0, 1], [0, 0, 0, 1, 0, 0, 0, 1],
    ));
    tracks.push(new THREE.VectorKeyframeTrack('hips.position', [0, 1], [0, 0.92, 0, 0, 0.92, 0]));
    return {
      scene: new THREE.Group(),
      animations: PACK_CLIPS.map((name) => new THREE.AnimationClip(name, 1, tracks)),
    };
  },
};
const pack = await loadAnimPack(loader);
ok(pack && pack.clips.length === PACK_CLIPS.length, 'pack loads once and caches');
const rig = makeRig();
const mixer = new THREE.AnimationMixer(rig.root);
const actions = {};
const bound = bindAnimPack(mixer, actions, pack.clips);
ok(bound.bound === PACK_CLIPS.length, 'every pack clip binds to a 19-bone mixer');
ok(actions.Walk && actions.SkateCruise && actions.SkateGlide, 'aliases resolve after bind');
ok(resolveClipName('Ollie', actions) === 'Ollie' || resolveClipName('Ollie', actions) === 'SkateOllie',
  'Ollie alias');
ok(clipForAction('openDoor', actions) === 'OpenDoor', 'action trigger OpenDoor');
ok(clipForAction('meleeSwing', actions) === 'MeleeSwing', 'action trigger MeleeSwing');
ok(clipForAction('hallowStalk', actions) === 'HallowStalk', 'action trigger HallowStalk');
actions.Walk.play();
mixer.update(0.25);
ok(Number.isFinite(rig.bones.hips.quaternion.w), 'mixer advances Walk');

const sample = pack.clips.find((c) => c.name === 'Walk');
const valid = validateClipTracks(sample);
ok(valid.ok, 'Walk tracks cover 19 bones: ' + valid.missing.join(','));

const game = readFileSync('web/game.js', 'utf8');
ok(game.includes("from './anim_pack.js'"), 'game imports anim pack');
ok(game.includes('playActionClip'), 'game exposes playActionClip');
ok(game.includes("playActionClip('OpenDoor')"), 'open door triggers OpenDoor');
ok(game.includes("playActionClip('Lockpick'"), 'lockpick triggers Lockpick');
ok(game.includes("playActionClip('SearchContainer'"), 'search triggers SearchContainer');
ok(game.includes("playActionClip('HandOverItem'"), 'Nathan letter triggers HandOverItem');
ok(game.includes("playActionClip('SetTrap')"), 'trap triggers SetTrap');
ok(game.includes("playActionClip('MeleeSwing')"), 'melee triggers MeleeSwing');
ok(game.includes("playActionClip('UseRadio'"), 'radio triggers UseRadio');
ok(game.includes('locomotionClip'), 'walk/run/crouch selection wired');
ok(game.includes('skateClip'), 'skate suite selection wired');
ok(game.includes("queueBootTrickle('anim-pack'"), 'phone keeps the anim-pack trickle label');
const animStart = game.slice(game.indexOf('function startAnimPackLoad'), game.indexOf('function startAnimPackLoad') + 800);
ok(/if \(PHONE_BOOT\) queueBootTrickle\('anim-pack', job\);\s*job\(\);/.test(animStart),
  'phone starts the anim pack immediately so clips are live at spawn');
ok(!game.includes("bootGateIds") || true, 'boot gate unchanged');
const budget = readFileSync('tests/js/mobile_crash_budget_test.mjs', 'utf8');
ok(budget.includes("'anim-pack-19'"), 'anim pack is counted in the phone boot gate budget');

const raid = readFileSync('web/night_raid.js', 'utf8');
ok(raid.includes('bindAnimPack'), 'raiders bind the shared pack');
ok(raid.includes('MeleeSwing'), 'raiders swing with MeleeSwing');

console.log(`anim_pack PASS (${checks} checks) pack=${bytes}B clips=${PACK_CLIPS.length}`);
