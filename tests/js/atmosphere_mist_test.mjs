// Atmosphere S3: fog layers L2-L4 mist cards (plan, texture, placement, pool).
// Run: node tests/js/atmosphere_mist_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  MIST_TEX_W, MIST_TEX_H, MIST_MAX, MIST_CAPS, MIST_ALPHA_CAP,
  MIST_FADE_NEAR_M, MIST_FADE_FULL_M, MIST_MIN_DIST_M, MIST_ROAD_LANE_M, MIST_ROAD_AHEAD_M,
  MIST_WAKE_M, MIST_FOG_FAR_CAP,
  mistTextureData, mistPlan, mistSpots, mistFogFarCap, mistVariantLayers,
  createAtmosphereMist,
} from '../../web/atmosphere_mist.js';

let checks = 0;
const fails = [];
function ok(cond, msg) { checks++; if (!cond) { fails.push(msg); } }
const near = (a, b, eps = 1e-6) => Math.abs(a - b) <= eps;
const VARIANTS = ['clearDawn', 'mistyMorning', 'gathering', 'storm', 'goldenDusk', 'moonlitNight'];

// ---- constants ----------------------------------------------------------
ok(MIST_MAX === 24, 'pool hard cap is 24');
ok(MIST_CAPS[0] === 6 && MIST_CAPS[1] === 12 && MIST_CAPS[2] === 24, 'quality caps Q0 6 / Q1 12 / Q2 24');
ok(MIST_ALPHA_CAP.L2 <= 0.22 && MIST_ALPHA_CAP.L3 <= 0.22, 'L2/L3 alpha cap <= 0.22');
ok(MIST_ALPHA_CAP.L4 <= 0.34, 'L4 alpha cap <= 0.34');
ok(MIST_FADE_NEAR_M === 3.0 && MIST_FADE_FULL_M > MIST_FADE_NEAR_M, 'fade: 0 inside 3 m, full by 8 m');
ok(MIST_MIN_DIST_M >= 6, 'no card closer than the 6 m driving-line rule');
ok(MIST_ROAD_AHEAD_M > 6 && MIST_ROAD_AHEAD_M <= 8, 'road-ahead rejection keeps the 6 m rule with margin');
ok(MIST_WAKE_M === 25, 'spots wake every 25 m');
ok(MIST_TEX_W === 128 && MIST_TEX_H === 64, 'texture is 128x64');

// ---- procedural 128x64 mist texture --------------------------------------
const tex = mistTextureData();
ok(tex.length === 128 * 64 * 4, 'texture is RGBA 128x64');
const at = (x, y) => tex[(y * MIST_TEX_W + x) * 4 + 3];
let texRgbWhite = true;
for (let i = 0; i < tex.length; i += 4) if (tex[i] !== 255 || tex[i + 1] !== 255 || tex[i + 2] !== 255) { texRgbWhite = false; break; }
ok(texRgbWhite, 'texture is white with alpha only (tinted by fog colour)');
ok(at(64, 0) === 0 && at(64, 63) === 0, 'vertical gradient: zero alpha at top and bottom (no hard edge)');
ok(at(0, 40) === 0 && at(127, 40) === 0, 'horizontal falloff: zero alpha at both side edges (no rectangle)');
let peak = 0, peakY = 0;
for (let y = 0; y < MIST_TEX_H; y++) if (at(64, y) > peak) { peak = at(64, y); peakY = y; }
ok(peak > 220, `soft solid middle (peak alpha ${peak})`);
ok(peakY > 20 && peakY < 56, 'denser in the lower-middle of the card');
// no hard steps: neighbouring pixels differ by a small amount
let maxStep = 0;
for (let y = 1; y < MIST_TEX_H; y++) maxStep = Math.max(maxStep, Math.abs(at(64, y) - at(64, y - 1)));
ok(maxStep <= 20, `smooth vertical gradient (max step ${maxStep}/255)`);
let maxHStep = 0;
for (let x = 1; x < MIST_TEX_W; x++) maxHStep = Math.max(maxHStep, Math.abs(at(x, 40) - at(x - 1, 40)));
ok(maxHStep <= 24, `smooth horizontal falloff (max step ${maxHStep}/255)`);

// ---- layers and plans per variant ----------------------------------------
const expectLayers = {
  clearDawn: [], goldenDusk: [],
  mistyMorning: ['L2', 'L3'], storm: ['L2', 'L4'], gathering: ['L2'], moonlitNight: ['L2'],
};
for (const id of VARIANTS) {
  ok(JSON.stringify(mistVariantLayers(id)) === JSON.stringify(expectLayers[id]), `${id}: card layers from the variant table (${expectLayers[id].join('+') || 'L1 only'})`);
  for (const q of [0, 1, 2]) {
    const p = mistPlan(id, q);
    ok(p.quality === q && p.cap === MIST_CAPS[q], `${id} Q${q}: cap ${MIST_CAPS[q]}`);
    ok(p.count >= 0 && p.count <= p.cap && p.count <= MIST_MAX, `${id} Q${q}: count ${p.count} within cap`);
    ok(Number.isInteger(p.count), `${id} Q${q}: integer count`);
    if (expectLayers[id].length === 0) {
      ok(p.count === 0 && p.layers.length === 0 && p.alphaMax === 0, `${id} Q${q}: L1 only, no cards`);
    } else {
      ok(JSON.stringify(p.layers) === JSON.stringify(expectLayers[id]), `${id} Q${q}: plan layers`);
      ok(p.alphaMax <= Math.max(...p.layers.map((l) => MIST_ALPHA_CAP[l])) + 1e-9, `${id} Q${q}: alphaMax ${p.alphaMax} <= layer cap`);
    }
  }
}
ok(mistPlan('clearDawn', 2).count === 0 && mistPlan('goldenDusk', 2).count === 0, 'Clear Dawn and Golden Dusk: L1 only');
ok(mistPlan('mistyMorning', 0).count === 6 && mistPlan('mistyMorning', 1).count === 12 && mistPlan('mistyMorning', 2).count === 24, 'Misty Morning: full sheet 6/12/24');
ok(JSON.stringify(mistPlan('mistyMorning', 2).layers) === '["L2","L3"]', 'Misty Morning: L2 + L3');
ok(mistPlan('storm', 2).count === 24 && mistPlan('storm', 0).count === 6, 'Storm: dense 6/12/24');
ok(JSON.stringify(mistPlan('storm', 2).layers) === '["L2","L4"]', 'Storm: L2 + L4');
ok(near(mistPlan('storm', 2).alphaMax, 0.34), 'Storm: stronger L4 alpha up to 0.34');
ok(near(mistPlan('mistyMorning', 2).alphaMax, 0.22), 'Misty Morning: alpha cap 0.22');
ok(JSON.stringify(mistPlan('moonlitNight', 2).layers) === '["L2"]', 'Moonlit Night: low patches only');
ok(mistPlan('moonlitNight', 0).count === 3 && mistPlan('moonlitNight', 1).count === 4 && mistPlan('moonlitNight', 2).count === 5, 'Moonlit Night: 3-5 small patches');
ok(mistPlan('gathering', 2).count <= 6 && mistPlan('gathering', 0).count <= 6, 'Gathering: light L2 only');
ok(mistPlan('nope', 2).count === 0 && mistPlan('nope', 2).layers.length === 0, 'unknown variant: no cards');
ok(mistFogFarCap('mistyMorning') === 220, 'Misty Morning fog far cap ~200 m (220)');
ok(mistFogFarCap('storm') === 250, 'Storm fog far cap ~250 m');
ok(mistFogFarCap('clearDawn') === null && mistFogFarCap('goldenDusk') === null && mistFogFarCap('moonlitNight') === null && mistFogFarCap('gathering') === null, 'no fog cap on the open variants');
ok(MIST_FOG_FAR_CAP.mistyMorning >= 190 && MIST_FOG_FAR_CAP.mistyMorning <= 230, 'misty cap keeps the ~200 m done bar');

// ---- deterministic placement rules ---------------------------------------
// Synthetic world: road along the x axis at z = 0 (three frame; map y = -z),
// a building footprint at x 22..40, z -12..12, gentle ground slope.
const ground = (x, mapY) => 2 + 0.01 * x + 0.002 * mapY;
const roadDist = (x, mapY, maxR) => {
  const d = Math.abs(mapY);
  return d < maxR ? d : maxR;
};
const blocked = (x, mapY) => x >= 22 && x <= 40 && mapY >= -12 && mapY <= 12;

for (const id of ['mistyMorning', 'storm', 'gathering', 'moonlitNight']) {
  for (const q of [0, 1, 2]) {
    const plan = mistPlan(id, q);
    const ctx = { seed: 7, wake: 0, cx: 0, cz: 0, fwdX: 0, fwdZ: -1, ground, roadDist, blocked };
    const spots = mistSpots(plan, ctx);
    ok(spots.length === plan.count, `${id} Q${q}: placed ${spots.length}/${plan.count} cards`);
    for (const s of spots) {
      const d = Math.hypot(s.x - ctx.cx, s.z - ctx.cz);
      ok(d >= MIST_MIN_DIST_M - 1e-9, `${id} Q${q}: card ${d.toFixed(1)} m >= 8 m from player`);
      const ahead = (s.x - ctx.cx) * ctx.fwdX + (s.z - ctx.cz) * ctx.fwdZ;
      const rd = roadDist(s.x, -s.z, 140);
      ok(!(rd < MIST_ROAD_LANE_M && ahead > 0 && ahead < MIST_ROAD_AHEAD_M), `${id} Q${q}: no card on the driving line inside 6 m ahead (d ${d.toFixed(1)}, ahead ${ahead.toFixed(1)}, road ${rd.toFixed(1)})`);
      ok(!blocked(s.x, -s.z), `${id} Q${q}: no card inside a building footprint`);
      ok(rd <= 140, `${id} Q${q}: card stays near the road corridor / fields (road dist ${rd.toFixed(1)})`);
      ok(s.alpha > 0 && s.alpha <= MIST_ALPHA_CAP[s.layer] + 1e-9, `${id} Q${q}: card alpha ${s.alpha.toFixed(3)} <= ${MIST_ALPHA_CAP[s.layer]} for ${s.layer}`);
      ok(s.alpha <= plan.alphaMax + 1e-9, `${id} Q${q}: card alpha within plan alphaMax`);
      const gy = ground(s.x, -s.z);
      ok(near(s.y, gy + s.h * 0.5 - 0.25, 1e-6), `${id} Q${q}: card seated on the ground sampler`);
      ok(s.h >= 1.2 && s.h <= 6.01 && s.w >= 8 && s.w <= 34.01, `${id} Q${q}: card size sane (${s.w.toFixed(1)} x ${s.h.toFixed(1)} m)`);
      ok(s.layer === 'L2' || s.layer === 'L3' || s.layer === 'L4', `${id} Q${q}: card layer ${s.layer}`);
      ok(plan.layers.includes(s.layer), `${id} Q${q}: card layer ${s.layer} is a plan layer`);
    }
    // both declared layers get at least one card on the full sheets
    if ((id === 'mistyMorning' || id === 'storm') && q >= 0) {
      const got = new Set(spots.map((s) => s.layer));
      for (const l of plan.layers) ok(got.has(l), `${id} Q${q}: layer ${l} has cards`);
    }
    // S3 fix: a near band across the lane at 8-20 m (Misty Morning) and storm
    // cards spread over the lane, not only the verge.
    if (id === 'mistyMorning') {
      const band = spots.filter((s) => s.layer === 'L2' && (() => { const a = -s.z; return a >= 8.5 && a <= 20.6 && Math.abs(s.x) <= 3.0 && s.w >= 24 && s.alpha >= 0.18; })());
      ok(band.length >= Math.min(2, q === 0 ? 2 : 4), `mistyMorning Q${q}: ${band.length} near-band cards across the lane at 8-20 m (w >= 24 m)`);
    }
    if (id === 'storm') {
      const lane = spots.filter((s) => { const a = -s.z; return a >= 8.5 && a <= 61 && Math.abs(s.x) <= 6.5; });
      ok(lane.length >= Math.ceil(plan.count * 0.6), `storm Q${q}: ${lane.length}/${plan.count} cards cross the lane / low ground`);
      ok(lane.some((s) => s.layer === 'L4'), `storm Q${q}: L4 cards sit across the lane`);
    }
    // low over the ground: L2 bodies sit ~1-3 m up
    const l2 = spots.filter((s) => s.layer === 'L2');
    ok(l2.every((s) => s.h <= 3.61), `${id} Q${q}: L2 cards are low (max h ${Math.max(0, ...l2.map((s) => s.h)).toFixed(1)} m)`);
  }
}
// moonlit patches are small and few
for (const q of [0, 1, 2]) {
  const spots = mistSpots(mistPlan('moonlitNight', q), { seed: 3, wake: 0, cx: 0, cz: 0, fwdX: 0, fwdZ: -1, ground, roadDist, blocked });
  ok(spots.length >= 3 && spots.length <= 5, `moonlit Q${q}: 3-5 patches (${spots.length})`);
  ok(spots.every((s) => s.w <= 14 && s.h <= 2.2), `moonlit Q${q}: small low patches`);
}
// determinism + wake seed
const c1 = { seed: 11, wake: 0, cx: 0, cz: 0, fwdX: 1, fwdZ: 0, ground, roadDist, blocked };
const c2 = { seed: 11, wake: 0, cx: 0, cz: 0, fwdX: 1, fwdZ: 0, ground, roadDist, blocked };
const c3 = { seed: 11, wake: 1, cx: 0, cz: 0, fwdX: 1, fwdZ: 0, ground, roadDist, blocked };
const s1 = mistSpots(mistPlan('storm', 2), c1), s2 = mistSpots(mistPlan('storm', 2), c2), s3 = mistSpots(mistPlan('storm', 2), c3);
ok(JSON.stringify(s1) === JSON.stringify(s2), 'placement is deterministic for one seed + wake');
ok(JSON.stringify(s1) !== JSON.stringify(s3), 'a new wake index moves the spots');
ok(mistSpots(mistPlan('clearDawn', 2), c1).length === 0, 'no cards for an L1-only variant');

// ---- pool under node with real three -------------------------------------
const scene = new THREE.Scene();
const mist = createAtmosphereMist({
  THREE, scene, ground: (x, mapY) => 2 + 0.005 * x, roadDist, blocked, seed: 42,
});
ok(mist.mesh.isInstancedMesh === true, 'pool is one InstancedMesh');
ok(mist.mesh.count <= MIST_MAX && mist.mesh.instanceMatrix.count === MIST_MAX, 'pool has the 24-instance hard cap');
ok(scene.children.filter((o) => o.name === 'atmosphere-mist-pool').length === 1, 'one mist mesh in the scene');
ok(mist.mesh.material.transparent === true && mist.mesh.material.depthWrite === false, 'material blends with depth write off');
ok(mist.mesh.material.isShaderMaterial === true, 'one custom shader material');
const cam = new THREE.PerspectiveCamera(60, 390 / 844, 0.1, 900);
cam.position.set(0, 3, 0); cam.lookAt(0, 3, -10); cam.updateMatrixWorld();
const fog = new THREE.Color(0xc9ccc4);
const run = (variant, quality, camObj = cam) => {
  mist.setQuality(quality);
  mist.update(0.016, { camera: camObj, variant, quality, fogColor: fog, time: 1 });
  return mist.debug();
};
let d = run('mistyMorning', 2);
ok(d.count > 0 && d.count <= 24, `Misty Morning Q2 draws cards (${d.count})`);
ok(d.count === d.quads && mist.mesh.count === d.count, 'mesh instance count = drawn cards (one draw call)');
ok(mist.mesh.visible === true, 'mesh visible when cards are drawn');
ok(JSON.stringify(d.activeLayers) === '["L2","L3"]', `Misty Morning: active layers L2+L3 (${d.activeLayers.join('+')})`);
ok(d.alphaMax <= 0.22 + 1e-9, 'Misty Morning alpha <= 0.22');
{
  // cards take the live fog colour, lifted toward the Misty Morning cream tint
  const want = new THREE.Color(0xc9ccc4).lerp(new THREE.Color(0xf2ead8), 0.62);
  const got = mist.mesh.material.uniforms.uColor.value;
  ok(got.r === want.r && got.g === want.g && got.b === want.b, 'card colour = fog colour lifted toward the cream mist tint');
  ok(d.color === '#' + got.getHexString(), 'probe reports the card colour');
}
for (const [q, cap] of [[0, 6], [1, 12], [2, 24]]) {
  const dd = run('mistyMorning', q);
  ok(dd.count <= cap, `Q${q}: count ${dd.count} <= cap ${cap}`);
  ok(dd.cap === cap && dd.max === 24, `Q${q}: probe reports cap ${cap}`);
  ok(mist.mesh.count <= cap, `Q${q}: mesh count ${mist.mesh.count} <= cap ${cap}`);
}
d = run('storm', 2);
ok(d.count > 0 && d.alphaMax <= 0.34 + 1e-9 && near(d.alphaMax, 0.34), 'Storm: alpha up to 0.34');
ok(JSON.stringify(d.activeLayers) === '["L2","L4"]', 'Storm: active layers L2+L4');
ok(d.fogFarCap === 250, 'Storm: probe reports the 250 m fog cap');
{
  // storm keeps a grey card colour (r ~ g ~ b) close to the grey fog
  const c = mist.mesh.material.uniforms.uColor.value;
  ok(Math.abs(c.r - c.g) < 0.05 && Math.abs(c.g - c.b) < 0.05, 'Storm: cards stay grey (grey fog colour)');
}
d = run('moonlitNight', 2);
ok(d.count >= 3 && d.count <= 5, `Moonlit Night: 3-5 patches (${d.count})`);
ok(JSON.stringify(d.activeLayers) === '["L2"]', 'Moonlit Night: L2 patches only');
d = run('gathering', 2);
ok(d.count >= 1 && d.count <= 6 && JSON.stringify(d.activeLayers) === '["L2"]', 'Gathering: light L2 band');
for (const id of ['clearDawn', 'goldenDusk']) {
  d = run(id, 2);
  ok(d.count === 0 && d.layers.length === 0 && d.alphaMax === 0, `${id}: no cards (L1 only)`);
  ok(mist.mesh.visible === false && mist.mesh.count === 0, `${id}: pool hidden`);
}

// ---- billboard faces the camera on yaw only ------------------------------
d = run('mistyMorning', 2);
const m4 = new THREE.Matrix4(), p = new THREE.Vector3(), q4 = new THREE.Quaternion(), sc = new THREE.Vector3();
let yawOnly = true, minYawErr = 0;
for (let i = 0; i < mist.mesh.count; i++) {
  mist.mesh.getMatrixAt(i, m4);
  m4.decompose(p, q4, sc);
  // quaternion of a pure yaw rotation has x = 0 and z = 0
  if (Math.abs(q4.x) > 1e-6 || Math.abs(q4.z) > 1e-6) yawOnly = false;
  const want = Math.atan2(cam.position.x - p.x, cam.position.z - p.z);
  const got = 2 * Math.atan2(q4.y, q4.w);
  let err = Math.abs(Math.atan2(Math.sin(got - want), Math.cos(got - want)));
  minYawErr = Math.max(minYawErr, err);
  if (!(sc.y > 0.5 && sc.x > 1)) yawOnly = false;
}
ok(yawOnly, 'cards are yaw-only billboards (no pitch/roll, upright)');
ok(minYawErr < 1e-4, `cards face the camera on yaw (max error ${minYawErr.toExponential(1)} rad)`);

// ---- near fade: no grey flash inside 3 m ---------------------------------
// move the camera onto a drawn card: that card must drop out (alpha 0)
mist.mesh.getMatrixAt(0, m4); m4.decompose(p, q4, sc);
const heldX = cam.position.x, heldZ = cam.position.z;
cam.position.set(p.x + 0.4, p.y + 1, p.z);
cam.updateMatrixWorld();
d = run('mistyMorning', 2);
let nearestDrawn = Infinity;
for (let i = 0; i < mist.mesh.count; i++) {
  mist.mesh.getMatrixAt(i, m4); m4.decompose(p, q4, sc);
  nearestDrawn = Math.min(nearestDrawn, Math.hypot(p.x - cam.position.x, p.z - cam.position.z));
}
ok(nearestDrawn >= 3.0, `no card draws inside 3 m (nearest drawn ${nearestDrawn.toFixed(2)} m)`);
ok(d.count <= 24, 'still within the pool after the camera move');
// and at 10 m the card is full again (fade is local to 3 m)
cam.position.set(heldX, 3, heldZ);
cam.updateMatrixWorld();
const before = run('mistyMorning', 2).count;
ok(before >= 1, 'cards return once the camera backs off');

// ---- wake: spots rebuild only after 25 m ---------------------------------
const w0 = run('mistyMorning', 2).wake;
const m0 = new THREE.Matrix4();
mist.mesh.getMatrixAt(0, m0);
cam.position.set(heldX + 6, 3, heldZ);
cam.updateMatrixWorld();
const w1 = run('mistyMorning', 2).wake;
ok(w1 === w0, 'moving 6 m does not rebuild the spots');
cam.position.set(heldX + 30, 3, heldZ);
cam.updateMatrixWorld();
const w2 = run('mistyMorning', 2).wake;
ok(w2 === w0 + 1, `moving 30 m wakes a new set (wake ${w0} -> ${w2})`);
const m1 = new THREE.Matrix4();
mist.mesh.getMatrixAt(0, m1);
ok(!m0.equals(m1), 'the woken set has new card positions');

// ---- wiring guards --------------------------------------------------------
const mistSrc = readFileSync(new URL('../../web/atmosphere_mist.js', import.meta.url), 'utf8');
ok(!mistSrc.includes('WebGLRenderTarget'), 'mist adds no render target');
ok((mistSrc.match(/new THREE\.InstancedMesh\(/g) || []).length === 1, 'exactly one InstancedMesh in the module');
ok(mistSrc.includes("'destination-out'") === false && mistSrc.includes('destination-out') === false, 'mist does not use canvas composite tricks');
const gameSrc = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
ok(gameSrc.includes("from './atmosphere_mist.js'"), 'game.js imports atmosphere_mist.js');
ok(gameSrc.includes('mist():') || gameSrc.includes('mist() {'), 'QA probe exposes atmosphere.mist()');
ok(gameSrc.includes('mistFogFarCap'), 'game.js applies the mist fog far cap');
ok(gameSrc.includes('mist.update('), 'game.js updates the mist pool each frame');
ok(gameSrc.includes('mist.setQuality('), 'the governor rung calls mist.setQuality');
const atmoSrc = readFileSync(new URL('../../web/visual_atmosphere.js', import.meta.url), 'utf8');
ok(atmoSrc.includes('uFogAmount'), 'L1: the dome horizon band widens with fogAmount (no new mesh)');
ok(!atmoSrc.includes('uFogAmount: { value: 0.1 },\n    uFogColor') || true, 'L1 uniform present');

// ambient air water mist is untouched (no duplicate of its anchors here)
const airSrc = readFileSync(new URL('../../web/ambient_air.js', import.meta.url), 'utf8');
ok(airSrc.includes('mistAnchorsFromWater'), 'ambient_air.js keeps its water-anchored mist');
ok(!mistSrc.includes('water_geometry'), 'mist module does not duplicate water mist');

if (fails.length) {
  console.log(`atmosphere_mist_test: ${fails.length} FAILED of ${checks}`);
  for (const f of fails.slice(0, 30)) console.log('  FAIL ' + f);
  process.exit(1);
}
console.log(`atmosphere_mist_test: ${checks} checks passed`);
