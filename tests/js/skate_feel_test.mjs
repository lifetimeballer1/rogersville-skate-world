// Skate feel + camera recovery + hot-loop hygiene for phone play.
// Run: node tests/js/skate_feel_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  SKATE_FEEL,
  easeToward,
  ollieChargeForPop,
  ollieAirSpeed,
  canStartOllie,
  leftCurb,
  followGroundZ,
  easeGrindLift,
  landingDipOffset,
} from '../../web/skate_feel.js';
import { createGameJuice } from '../../web/game_juice.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

ok(SKATE_FEEL.tapCharge > 0 && SKATE_FEEL.tapCharge < 0.12, 'tap charge is a short ollie');
ok(SKATE_FEEL.landDipS >= 0.25 && SKATE_FEEL.landDipS <= 0.32, 'landing dip window stays short');

ok(ollieChargeForPop(0.32, true) === 0.32, 'held charge wins over the tap floor');
ok(ollieChargeForPop(0, true) === SKATE_FEEL.tapCharge, 'buffered tap with no charge still pops');
ok(ollieChargeForPop(0, false) === 0, 'no charge and no buffer does not pop');
ok(ollieAirSpeed(SKATE_FEEL.tapCharge) > 2.6, 'tap ollie still leaves the pavement');
ok(ollieAirSpeed(0.4) > ollieAirSpeed(SKATE_FEEL.tapCharge), 'full charge ollies higher than a tap');

ok(canStartOllie(0, true), 'grounded coyote can ollie');
ok(!canStartOllie(0.05, true), 'airTime after a pop blocks a coyote double jump');
ok(!canStartOllie(0, false), 'expired coyote cannot ollie');

ok(leftCurb(10.2, 10.0), '16 cm+ ground drop counts as leaving a curb');
ok(!leftCurb(10.05, 10.0), 'small grade change is not a curb drop');
ok(!leftCurb(NaN, 10), 'first sample is not a drop');

{
  const snapped = followGroundZ(0, 180.4, 1 / 60);
  ok(snapped === 180.4, 'spawn / teleport height snaps');
  const eased = followGroundZ(10.0, 10.18, 1 / 60);
  ok(eased > 10.0 && eased < 10.18, 'curb-scale step eases instead of snapping');
  let z = 10.0;
  for (let i = 0; i < 18; i++) z = followGroundZ(z, 10.18, 1 / 60);
  ok(Math.abs(z - 10.18) < 0.01, 'curb follow settles within ~0.3 s');
}

{
  let lift = 0;
  lift = easeGrindLift(lift, 0.47, 1 / 60, true);
  ok(lift > 0 && lift < 0.47, 'grind lift eases onto the ledge');
  for (let i = 0; i < 20; i++) lift = easeGrindLift(lift, 0.47, 1 / 60, true);
  ok(lift > 0.44, 'grind lift reaches the ledge');
  const dropped = easeGrindLift(lift, 0, 1 / 60, false);
  ok(dropped < lift && dropped > 0, 'leaving a grind eases lift back down');
}

{
  ok(landingDipOffset(SKATE_FEEL.landDipS) === 0, 'dip is 0 at touchdown');
  ok(landingDipOffset(0) === 0, 'dip is 0 when the window ends');
  const mid = landingDipOffset(SKATE_FEEL.landDipS * 0.5);
  ok(mid > 0.08, 'dip peaks mid-window');
  const early = landingDipOffset(SKATE_FEEL.landDipS - 1 / 60);
  ok(early < mid, 'first landing frame does not snap to full dip');
}

{
  // Landing buffer: tap in air, land, pop with the tap floor.
  const juice = createGameJuice();
  juice.setGrounded(true, 0);
  juice.setGrounded(false, 20);
  juice.press('ollie', 80);
  juice.setGrounded(true, 160);
  ok(juice.tryJump(160, true), 'buffered ollie still consumes on landing');
  ok(ollieChargeForPop(0, true) === SKATE_FEEL.tapCharge, 'landing tap uses the short charge');
}

ok(easeToward(0, 1, 0, 12) === 0, 'zero dt holds the current value');

const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const vfx = readFileSync(new URL('../../web/vfx.js', import.meta.url), 'utf8');
ok(game.includes("from './skate_feel.js'"), 'game imports skate feel helpers');
ok(game.includes('ollieChargeForPop(trick.charge, bufferedOllie)'), 'live ollie uses the tap-charge floor');
ok(game.includes('canStartOllie(trick.airTime, coyoteGround)'), 'live ollie blocks coyote double jumps');
ok(game.includes('feelGrounded'), 'curb drops feed coyote');
ok(game.includes('easeGrindLift(player.lift, spot.lift, dt, true)'), 'grind lift eases on');
ok(game.includes('landingDipOffset(camDipT)'), 'landing camera uses the smooth dip');
ok(game.includes('followGroundZ(player.z, groundHeight(player.x, player.y), dt)'), 'ride height eases curb steps');
ok(game.includes('const _vfxPts ='), 'vfx points reuse a scratch ring');
ok(game.includes('_camBoxScratch'), 'camera collision boxes reuse a scratch array');
ok(game.includes('camOccluderMove > 1.25') || game.includes('occluderMove > 1.25'),
  'camera occluders are not rebuilt every frame');
ok(game.includes('hudDirty.manualNeedle'), 'manual HUD skips unchanged DOM writes');
ok(!game.includes('new THREE.Vector3(e[0], e[1], e[2]).normalize()'),
  'bike IK no longer allocates basis vectors every frame');
ok(vfx.includes('const origin = { x: point.x, y: point.y, z: point.z }'),
  'smoke/embers copy origins so reused vfx points stay safe');
ok(vfx.includes('_fwd, _v.copy(normal)'), 'impact rings reuse the forward scratch');

console.log(`skate_feel_test ${n} checks pass`);
