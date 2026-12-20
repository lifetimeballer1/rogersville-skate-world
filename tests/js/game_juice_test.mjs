// Skate & combat juice: input buffers, coyote, hit-stop decay, camera clamps.
// Run: node tests/js/game_juice_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { register } from 'node:module';
import {
  JUICE,
  createActionBuffer,
  createCoyote,
  createMeleeBuffer,
  createHitStop,
  hitStopMsFor,
  createCameraImpulse,
  clampCameraImpulse,
  speedFeel,
  applyChaseJuice,
  hitFlash,
  knockbackImpulse,
  juiceBurstRecipe,
  createJuiceParticlePool,
  createGameJuice,
} from '../../web/game_juice.js';
import {
  createChaseCameraSolver,
  applyChaseJuiceHook,
  cameraInsideAny,
} from '../../web/chase_camera.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

ok(JUICE.jumpBufferMs === 120, 'jump buffer is 120 ms');
ok(JUICE.dodgeBufferMs === 120, 'dodge buffer is 120 ms');
ok(JUICE.coyoteMs === 100, 'coyote window is 100 ms');
ok(JUICE.hitStopMinMs === 35 && JUICE.hitStopMaxMs === 65, 'heavy hit-stop band 35-65 ms');

// ---- input buffering -------------------------------------------------------
{
  const jump = createActionBuffer(JUICE.jumpBufferMs);
  jump.press(1000);
  ok(jump.pending(1000), 'jump press is pending immediately');
  ok(jump.pending(1119), 'jump still buffered at 119 ms');
  ok(jump.consume(1120), 'jump consumes at the 120 ms edge');
  ok(!jump.consume(1121), 'consumed jump cannot fire twice');

  jump.press(2000);
  ok(!jump.pending(2121), 'jump buffer expires after 120 ms');
  ok(!jump.consume(2121), 'late jump press is dropped');

  const dodge = createActionBuffer(JUICE.dodgeBufferMs);
  dodge.press(50);
  ok(dodge.consume(170), 'dodge buffer accepts a 120 ms late tap');
  dodge.press(300);
  ok(!dodge.consume(421), 'dodge buffer rejects 121 ms');
}

{
  const juice = createGameJuice();
  juice.press('ollie', 0);
  juice.setGrounded(false, 0);
  ok(!juice.tryJump(150, false), 'airborne ollie after coyote does not fire');
  juice.press('ollie', 160);
  juice.setGrounded(true, 200);
  ok(juice.tryJump(200, true), 'buffered ollie fires on landing within 120 ms');

  juice.press('dodge', 200);
  ok(juice.tryDodge(310), 'dodge tap buffered across 110 ms');
  juice.press('dodge', 400);
  ok(!juice.tryDodge(530), 'dodge tap expires after 120 ms');
}

// ---- coyote time -----------------------------------------------------------
{
  const coyote = createCoyote(JUICE.coyoteMs);
  coyote.setGrounded(true, 0);
  ok(coyote.canAct(0), 'grounded rider can ollie');
  coyote.setGrounded(false, 1000);
  ok(coyote.canAct(1099), 'coyote still open 99 ms after leaving ground');
  ok(coyote.canAct(1100), 'coyote still open at 100 ms');
  ok(!coyote.canAct(1101), 'coyote closes after 100 ms');
  ok(coyote.remaining(1050) === 50, 'coyote remaining counts down');

  const juice = createGameJuice();
  juice.setGrounded(true, 0);
  juice.setGrounded(false, 10);
  juice.press('jump', 90);
  ok(juice.tryJump(90), 'coyote + buffer: jump just after leaving ground');
  juice.setGrounded(true, 200);
  juice.setGrounded(false, 210);
  juice.press('jump', 330);
  ok(!juice.tryJump(330), 'jump after coyote expires is rejected');
}

// ---- melee combo / swing buffer -------------------------------------------
{
  const melee = createMeleeBuffer(JUICE.meleeBufferMs);
  melee.press(0);
  ok(!melee.consume(20, true), 'swing buffer holds while a swing is active');
  ok(melee.pending(20), 'held swing tap stays pending');
  ok(melee.consume(40, false), 'buffered swing fires when the previous swing ends');
  melee.tick(40);
  ok(melee.combo() === 1, 'first swing starts combo at 1');
  melee.press(180);
  ok(melee.consume(200, false), 'follow-up tap inside combo window fires');
  melee.tick(200);
  ok(melee.combo() === 2, 'combo advances on a buffered follow-up');
  melee.press(800);
  ok(melee.consume(820, false), 'late swing still fires as a fresh attack');
  melee.tick(820);
  ok(melee.combo() === 1, 'combo resets after the window');
}

// ---- hit-stop decay --------------------------------------------------------
{
  ok(hitStopMsFor('crowbar', 1) >= 35 && hitStopMsFor('crowbar', 1) <= 65,
    'crowbar hit-stop sits in 35-65 ms');
  ok(hitStopMsFor('bail', 1.2) >= 35 && hitStopMsFor('bail', 1.2) <= 65,
    'bail hit-stop sits in 35-65 ms');
  ok(hitStopMsFor('crowbar', 9) === 65, 'hit-stop never exceeds 65 ms');
  ok(hitStopMsFor('heavy', 0.1) === 35, 'heavy hit-stop never drops below 35 ms');

  const stop = createHitStop();
  const first = stop.tick(1 / 60);
  ok(!first.frozen && first.simDt > 0, 'idle hit-stop does not freeze');
  stop.trigger('crowbar', 1);
  const armed = stop.remainingMs();
  ok(armed >= 35 && armed <= 65, 'triggered crowbar freeze is 35-65 ms');
  const a = stop.tick(0.016);
  ok(a.frozen, 'first 16 ms of hit-stop keeps the sim frozen');
  ok(a.remainingMs < armed, 'hit-stop remaining decays');
  ok(a.simDt === 0, 'frozen frames contribute 0 sim dt');
  let guard = 0;
  let last = a;
  while (stop.isFrozen() && guard < 12) {
    last = stop.tick(0.016);
    guard++;
  }
  ok(!stop.isFrozen(), 'hit-stop fully decays');
  ok(guard <= 5, '65 ms freeze lasts only a handful of 16 ms frames');
  const after = stop.tick(0.016);
  ok(!after.frozen && after.simDt === 0.016, 'sim dt returns after hit-stop ends');
  ok(last.remainingMs === 0, 'decay lands on zero remaining');

  stop.trigger(80);
  ok(stop.remainingMs() === 65, 'raw trigger is clamped to 65 ms');
}

// ---- camera impulse clamping ----------------------------------------------
{
  const wild = clampCameraImpulse({
    ox: 4, oy: -3, oh: 2, roll: 1, fovAdd: 40, lag: 9, trauma: 8,
  });
  ok(Math.hypot(wild.ox, wild.oy) <= JUICE.camMaxOffsetM + 1e-9,
    'xy impulse is clamped to camMaxOffsetM');
  ok(Math.abs(wild.oh) <= JUICE.camMaxHeightM, 'height impulse is clamped');
  ok(Math.abs(wild.roll) <= JUICE.camMaxRollRad, 'roll impulse is clamped');
  ok(wild.fovAdd <= JUICE.camMaxFovAdd, 'fov add is clamped');
  ok(wild.lag <= 0.18, 'lag is clamped');
  ok(wild.trauma <= 1, 'trauma is clamped');

  const cam = createCameraImpulse();
  cam.kick('bail', 1, 0, 9);
  const kicked = cam.sample();
  ok(Math.hypot(kicked.ox, kicked.oy) <= JUICE.camMaxOffsetM + 1e-9,
    'bail kick stays inside the nausea cap');
  ok(Math.abs(kicked.oh) <= JUICE.camMaxHeightM, 'bail height stays inside the cap');
  for (let i = 0; i < 30; i++) cam.tick(1 / 60, { speed: 8, maxV: 8 });
  const settled = cam.sample();
  ok(Math.hypot(settled.ox, settled.oy) < 0.01, 'impulse decays toward rest');

  const cruise = speedFeel(8 * 0.7, 8);
  ok(cruise.fovAdd > 0.4, 'cruise speed adds a gentle FOV pull');
  const sprint = speedFeel(8, 8);
  ok(sprint.fovAdd > cruise.fovAdd, 'sprint FOV pull exceeds cruise');
  ok(sprint.fovAdd <= JUICE.camMaxFovAdd, 'sprint FOV stays under the cap');
  ok(sprint.lines > 0, 'sprint enables speed lines');
  const idle = speedFeel(1, 8);
  ok(idle.fovAdd === 0 && idle.lines === 0, 'low speed adds no FOV or lines');
}

// ---- chase camera hook: juice must not clip walls --------------------------
{
  const wall = [2, 6, -2, 2];
  const solver = createChaseCameraSolver();
  const juice = createGameJuice();
  const dt = 1 / 60;
  let pose = null;
  for (let i = 0; i < 45; i++) {
    pose = solver.step(dt, {
      x: 0, y: 0, h: 0, yaw: 0, pitch: 0.12,
      dist: 3.7, camH: 1, look: 1.05, base: 0,
      bbs: [wall],
    });
  }
  const restX = pose.camX, restY = pose.camY;
  juice.kick('bail', 1, 0, 1.3);
  juice.camera.tick(0, { speed: 8, maxV: 8 });
  const shaken = solver.step(dt, {
    x: 0, y: 0, h: 0, yaw: 0, pitch: 0.12,
    dist: 3.7, camH: 1, look: 1.05, base: 0,
    bbs: [wall],
    juice,
  });
  ok(!cameraInsideAny(shaken.camX, shaken.camY, [wall], 0.01),
    'juice kick never buries the lens in the wall');
  ok(Math.hypot(shaken.camX - restX, shaken.camY - restY) <= JUICE.camMaxOffsetM + 0.04,
    'juice offset stays small versus the unshaken boom');
  ok(Math.abs(solver.state.camX - restX) < 0.08,
    'solver state stays on the collision-safe boom');

  const pose2 = { camX: 1.2, camY: 0, camH: 2, lookX: 0, lookY: 0 };
  juice.kick('damage', -1, 0, 1.3);
  applyChaseJuiceHook(pose2, juice, { px: 0, py: 0, bbs: [wall] });
  ok(!cameraInsideAny(pose2.camX, pose2.camY, [wall], 0.01),
    'applyChaseJuiceHook rejects a clip into the wall');

  const open = { camX: 0, camY: -3.7, camH: 2, lookX: 0, lookY: 0 };
  const before = open.camY;
  applyChaseJuice(open, { ox: 0, oy: -0.04, oh: 0.02, roll: 0, fovAdd: 1, lag: 0, trauma: 0.2 });
  ok(open.camY !== before, 'open-ground juice still offsets the pose');
}

// ---- hit flash, knockback, pooled particles --------------------------------
{
  const flash = hitFlash('damage', 1);
  ok(flash.intensity > 0 && flash.durationMs <= 90, 'damage flash is brief');
  const knock = knockbackImpulse(3, 0, 1, 1);
  ok(knock.vx > 0 && Math.abs(knock.vy) < 1e-9, 'knockback follows the hit vector');

  const pool = createJuiceParticlePool(32);
  const spawned = pool.burst(juiceBurstRecipe('ink', 1), 0, 0, 0, 1, 0);
  ok(spawned > 0 && pool.live() === spawned, 'ink burst fills the pool');
  const capSpawn = pool.burst(juiceBurstRecipe('hallow', 2), 0, 0, 0);
  ok(pool.live() <= pool.cap, 'pool never exceeds its cap');
  ok(capSpawn >= 0, 'overflow burst drops extras instead of growing');
  for (let i = 0; i < 40; i++) pool.tick(1 / 60);
  ok(pool.live() === 0, 'pooled particles expire without leftover slots');

  const recLand = juiceBurstRecipe('land', 1);
  const recGrind = juiceBurstRecipe('grind', 1);
  ok(recLand.count > 0, 'landing recipe asks for asphalt dust');
  ok(recGrind.sparks > 0, 'grind recipe asks for metallic sparks');
}

// ---- source fences ---------------------------------------------------------
{
  const juiceSrc = readFileSync(new URL('../../web/game_juice.js', import.meta.url), 'utf8');
  const camSrc = readFileSync(new URL('../../web/chase_camera.js', import.meta.url), 'utf8');
  const vfxSrc = readFileSync(new URL('../../web/vfx.js', import.meta.url), 'utf8');
  const gameSrc = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
  ok(!juiceSrc.includes("from 'three'") && !juiceSrc.includes('from "three"'),
    'game_juice.js stays THREE-free');
  ok(!juiceSrc.includes('createOscillator'), 'juice layer adds no synth audio');
  ok(!juiceSrc.includes('AudioContext'), 'juice layer adds no audio context');
  ok(camSrc.includes("from './game_juice.js'"), 'chase_camera hooks game_juice');
  ok(camSrc.includes('applyChaseJuiceHook'), 'chase_camera exports the wall-safe hook');
  ok(vfxSrc.includes("from './game_juice.js'"), 'vfx hooks game_juice recipes');
  ok(vfxSrc.includes('asphaltDust') && vfxSrc.includes('inkSplash') && vfxSrc.includes('speedLines'),
    'vfx exposes pooled juice bursts');
  ok(gameSrc.includes("from './game_juice.js'"), 'game.js imports the live juice facade');
  ok(gameSrc.includes('createGameJuice'), 'game.js constructs live skate/combat juice');
  ok(gameSrc.includes('juice: gameJuice') || gameSrc.includes('juice:gameJuice'),
    'chase camera receives the live juice impulse');
}

// ---- vfx juice bursts stay inside the phone budget -------------------------
{
  const threeUrl = new URL('../../web/three.module.js', import.meta.url).href;
  register('data:text/javascript,' + encodeURIComponent(
    `export async function resolve(spec, ctx, next) {
       if (spec === 'three') return { url: ${JSON.stringify(threeUrl)}, shortCircuit: true };
       return next(spec, ctx);
     }`));
  const grad = { addColorStop() {} };
  globalThis.document = {
    createElement: () => ({
      width: 0, height: 0,
      getContext: () => ({
        clearRect() {}, fillRect() {}, beginPath() {}, ellipse() {}, fill() {},
        createRadialGradient: () => grad, createLinearGradient: () => grad,
      }),
    }),
  };
  const THREE = await import('three');
  const { createEffects, VFX_PHONE_PARTICLE_BUDGET } = await import('../../web/vfx.js');
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, 390 / 844, 0.1, 100);
  const vfx = createEffects({ scene, camera, ground: () => 0 });
  vfx.setQuality(1);
  const pt = { x: 0, y: 0.1, z: 0 };
  vfx.asphaltDust(pt, { kind: 'land' });
  ok(vfx.debug().solid > 0, 'asphalt dust spawns solid cards');
  vfx.grindSparks(pt, { x: 0, y: 1, z: 0 });
  ok(vfx.debug().streak > 0, 'grind sparks spawn streaks');
  vfx.inkSplash(pt, { dirX: 1, dirZ: 0 });
  vfx.juiceBurst('hallow', pt, { dirX: 0, dirZ: 1 });
  vfx.speedLines(pt, { x: 0, z: 1 }, { intensity: 1 });
  vfx.update(1 / 60);
  ok(vfx.debug().live <= VFX_PHONE_PARTICLE_BUDGET,
    'juice bursts stay inside the 900 phone particle budget');
  for (let i = 0; i < 80; i++) {
    vfx.speedLines(pt, { x: 0, z: 1 }, { intensity: 1 });
    vfx.update(1 / 60);
  }
  ok(vfx.debug().live <= VFX_PHONE_PARTICLE_BUDGET,
    'repeated speed lines cannot blow the phone budget');
  vfx.dispose();
}

console.log(`game_juice_test ${n} checks pass`);
