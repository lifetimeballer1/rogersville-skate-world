// v4 Eli / story NPC / night raider look: matte watercolor PBR, directional
// rim, night lift wiring, raider enhance/dispose, and mobile combo HUD.
// Run: node tests/js/v4_character_look_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  enhanceModelLook, disposeRiderLook, WATERCOLOR_LOOK, setModelLookNight,
} from '../../web/player_look.js';
import { createNightRaid } from '../../web/night_raid.js';

function makeV4Clone(name) {
  const root = new THREE.Group();
  root.name = name + '_Root';
  const bodyMat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, roughness: 0.88, metalness: 0, map: new THREE.Texture(),
  });
  bodyMat.name = 'mat_' + name;
  bodyMat.specularIntensity = 0.16;
  bodyMat.side = THREE.DoubleSide;
  const inkMat = new THREE.MeshPhysicalMaterial({
    color: 0x040303, roughness: 1, metalness: 0,
  });
  inkMat.name = 'ink';
  inkMat.specularIntensity = 0;
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.6, 0.3), bodyMat);
  body.name = name + '_Body';
  const ink = new THREE.Mesh(new THREE.BoxGeometry(0.42, 1.62, 0.32), inkMat);
  ink.name = name + '_ink';
  root.add(body, ink);
  return { root, body, ink, bodyMat, inkMat };
}

const eli = makeV4Clone('eli-v4-hero');
enhanceModelLook(eli.root, { pedestrian: false });
const body = eli.body.material;
const ink = eli.ink.material;

assert.equal(!!body.isMeshPhysicalMaterial, false, 'Eli body is standard after look');
assert.equal(body.isMeshStandardMaterial, true, 'Eli body converted to MeshStandardMaterial');
assert.equal(eli.bodyMat.isMeshPhysicalMaterial, true, 'Eli template stays physical');
assert.equal(eli.bodyMat.roughness, 0.88, 'Eli template roughness untouched');
assert.equal(eli.bodyMat.specularIntensity, 0.16, 'Eli template specular untouched');
assert.equal(body.metalness, WATERCOLOR_LOOK.metalness, 'Eli metalness is watercolor 0');
assert.ok(body.roughness >= WATERCOLOR_LOOK.roughnessMin, 'Eli roughness is matte');
assert.equal(body.envMapIntensity, WATERCOLOR_LOOK.envMapIntensity, 'Eli env intensity capped');
assert.equal(body.side, THREE.DoubleSide, 'authored double-sided body kept');
assert.equal(body.map, eli.bodyMat.map, 'Eli atlas stays shared');
assert.equal(ink.roughness, WATERCOLOR_LOOK.inkRoughness, 'ink roughness locked');
assert.equal(ink.envMapIntensity, WATERCOLOR_LOOK.inkEnvMapIntensity, 'ink env locked');
assert.equal(ink.userData.__rswRimUniforms, undefined, 'ink hull still has no rim');
assert.ok(body.userData.__rswRimUniforms, 'Eli body gets the rim');

const shader = { uniforms: {}, fragmentShader: '#include <common>\n#include <opaque_fragment>' };
body.onBeforeCompile(shader, {});
assert.ok(shader.fragmentShader.includes('directionalLights[ 0 ].direction'),
  'rim reads the existing key light direction');
assert.ok(shader.fragmentShader.includes('outgoingLight *= rswCel'),
  'cel contrast multiplies outgoing light');
assert.match(body.customProgramCacheKey(), /^rsw-rim-v2\|/, 'rim cache key bumped');

setModelLookNight(1);
assert.ok(Math.abs(body.emissiveIntensity - 0.50) < 1e-6, 'Eli night lift still applies');
setModelLookNight(0);

disposeRiderLook(eli.root);
assert.equal(eli.body.material, eli.bodyMat, 'dispose restores Eli template body');
assert.equal(eli.ink.material, eli.inkMat, 'dispose restores Eli template ink');

// Raiders take the same look path and release owned clones on clear.
const raider = makeV4Clone('raider-night');
raider.root.animations = [];
let enhanced = 0;
let disposed = 0;
const raid = createNightRaid({
  THREE,
  scene: new THREE.Scene(),
  getPieces: () => [],
  footprintOf: () => ({ cx: 0, cy: 0, hw: 1, hd: 1 }),
  getSite: () => ({ id: 'site', polygon_m: [[0, 0], [4, 0], [4, 4], [0, 4]] }),
  getClaimedSiteId: () => 'site',
  actorModel: () => raider.root,
  enhanceActor: (clone) => { enhanced += 1; enhanceModelLook(clone, { pedestrian: true }); },
  disposeActorLook: (clone) => { disposed += 1; disposeRiderLook(clone); },
  onBanner: () => {},
});
assert.equal(raid.start(2, { wave: 1, hitDamage: 1, interval: 2.5 }), true, 'raid starts');
assert.equal(enhanced, 1, 'raider clone is enhanced once');
const live = raid.group.getObjectByName('night-raider-0');
assert.ok(live, 'raider actor spawned');
let liveBody = null;
live.traverse((o) => { if (o.isMesh && /_Body$/.test(o.name || '')) liveBody = o; });
assert.ok(liveBody && liveBody.material.isMeshStandardMaterial, 'live raider body is standard');
assert.equal(liveBody.castShadow, false, 'raider look uses pedestrian shadow budget');
raid.clear();
assert.equal(disposed, 1, 'raid clear disposes the raider look');
assert.equal(raider.bodyMat.roughness, 0.88, 'shared raider template stays authored');

const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
assert.ok(game.includes('setModelLookNight(todNight)'), 'free-skate TOD updates character night lift');
assert.ok(game.includes('enhanceActor: (clone) => enhanceModelLook(clone, { pedestrian: true })'),
  'game wires raider look enhance');
assert.ok(game.includes("state.comboTimer.toFixed(1)"), 'combo HUD shows remaining window');

const hud = readFileSync(new URL('../../web/touch_hud.js', import.meta.url), 'utf8');
assert.ok(hud.includes("top: calc(108px + env(safe-area-inset-top, 0px))"),
  'spot hint sits below the combo pill');
assert.ok(hud.includes("top: calc(148px + env(safe-area-inset-top, 0px))"),
  'minimap sits below the spot hint');
assert.ok(hud.includes("'lostpointercapture'"), 'stick releases on lost capture');
assert.ok(!hud.includes("'pointerleave'"), 'stick no longer dumps steer on pointerleave');
assert.ok(hud.includes("walkBtn.addEventListener('pointerdown'"), 'walk toggles on pointerdown');

console.log('PASS v4 character look: watercolor PBR, directional rim, raider hygiene, mobile HUD');
